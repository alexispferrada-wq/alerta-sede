// ALERTA SEDE · Worker de verificacion de fotos con Workers AI (Pilar 5)
//
// POST /verificar-foto  { imagen_base64, categoria, descripcion }
//   1) Hash SHA-256 de la imagen: si ya fue usada -> RECHAZADA (foto_reutilizada)
//   2) Vision IA: ¿coincide la imagen con la categoria/descripcion declarada?
//   3) Deteccion de objetos: devuelve cajas (rostros/patentes/personas) para
//      que la API del VPS difumine esas zonas ANTES de persistir la imagen.
// La imagen cruda nunca se guarda en este Worker.
export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (req.method === "GET" && url.pathname === "/") {
      return json({ ok: true, servicio: "alerta-sede-ia" });
    }
    if (req.method !== "POST" || url.pathname !== "/verificar-foto") {
      return json({ error: "ruta no encontrada" }, 404);
    }

    let cuerpo;
    try {
      cuerpo = await req.json();
    } catch {
      return json({ error: "JSON invalido" }, 400);
    }
    const b64 = cuerpo.imagen_base64 || "";
    if (!b64) return json({ error: "falta imagen_base64" }, 400);

    const bytes = Uint8Array.from(atob(b64), (c) => c.charCodeAt(0));
    const hashBuf = await crypto.subtle.digest("SHA-256", bytes);
    const hash = [...new Uint8Array(hashBuf)].map((b) => b.toString(16).padStart(2, "0")).join("");

    const previo = await env.HASHES.get(hash);
    if (previo) {
      return json({ veredicto: "RECHAZADA", motivo: "foto_reutilizada", hash_sha256: hash });
    }

    // 2) Vision: coherencia imagen vs categoria/descripcion declarada.
    const prompt =
      `Analiza la imagen. El alumno declara categoria "${cuerpo.categoria || ""}" ` +
      `y descripcion "${cuerpo.descripcion || ""}". Responde SOLO un JSON valido, sin texto extra, ` +
      `con esta forma exacta: {"coincide": true, "confianza": 0.85, "motivo": "texto breve"}. ` +
      `REGLAS ESTRICTAS: coincide=true solo si se ve claramente lo declarado en la imagen. ` +
      `Describe SOLO elementos visibles. NO infieras instituciones, uniformes, personas ni hechos ` +
      `que no se distingan claramente (ejemplo: no afirmes que hay policias o carabineros si no ` +
      `se ven insignias legibles). Si la imagen parece una FOTO DE UNA PANTALLA o monitor ` +
      `(brillo uniforme, bordes de pantalla, reflejos, pixeles de pantalla), coincide=false y ` +
      `motivo="parece foto de pantalla, no escena real". Si hay duda razonable, coincide=false y confianza baja.`;
    let vision = { coincide: false, confianza: 0, motivo: "sin respuesta del modelo" };
    try {
      const r = await env.AI.run("@cf/meta/llama-3.2-11b-vision-instruct", {
        image: [...bytes],
        prompt,
        max_tokens: 200,
      });
      const texto =
        typeof r?.response === "string" ? r.response : JSON.stringify(r?.response ?? r ?? "");
      const m = texto.match(/\{[\s\S]*\}/);
      if (m) vision = { ...vision, ...JSON.parse(m[0]) };
    } catch (e) {
      return json({ veredicto: "ERROR_IA", motivo: String(e), hash_sha256: hash }, 502);
    }

    // 3) Deteccion: cajas para difuminar en el servidor (rostros/patentes).
    let detecciones = [];
    try {
      const d = await env.AI.run("@cf/facebook/detr-resnet-50", { image: [...bytes] });
      detecciones = Array.isArray(d) ? d : d?.detections || [];
    } catch {
      detecciones = [];
    }

    const veredicto = !vision.coincide ? "RECHAZADA" : vision.confianza >= 0.7 ? "APROBADA" : "EN_REVISION";
    // Registrar el hash solo tras una verificacion exitosa: un error de IA no quema la foto.
    await env.HASHES.put(hash, new Date().toISOString());
    return json({
      veredicto,
      motivo: vision.motivo,
      confianza: vision.confianza,
      hash_sha256: hash,
      detecciones,
    });
  },
};

function json(obj, status = 200) {
  return new Response(JSON.stringify(obj), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

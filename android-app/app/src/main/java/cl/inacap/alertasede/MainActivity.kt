package cl.inacap.alertasede

import android.app.Activity
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Intent
import android.os.Build
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.enableEdgeToEdge
import androidx.activity.result.contract.ActivityResultContracts
import androidx.core.app.NotificationCompat
import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Checkbox
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.layout.layout
import androidx.compose.ui.platform.LocalContext
import androidx.core.content.ContextCompat
import kotlin.math.asin
import kotlin.math.cos
import kotlin.math.pow
import kotlin.math.sin
import kotlin.math.sqrt
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.unit.Density
import android.Manifest
import android.content.Context
import android.content.pm.PackageManager
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.location.LocationManager
import android.util.Base64
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import cl.inacap.alertasede.ui.theme.AlertaSedeTheme
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import org.json.JSONObject
import java.io.ByteArrayOutputStream
import java.net.HttpURLConnection
import java.net.URL

// La app NO calcula reglas: solo muestra lo que el servidor ya evaluó.
// API publica via Cloudflare Tunnel: https://alertasede.tusitioya.cl (mismo resultado en emulador y telefono fisico).
private const val BASE_URL = "https://alertasede.tusitioya.cl"

data class Pilar(
    val nombre: String, val nivel: String, val motivo: String, val hora: String,
    val detalle: String = ""
)

fun ordenNivel(nivel: String): Int = when (nivel) {
    "ROJA" -> 3
    "AMARILLA" -> 2
    "SIN_DATOS" -> 1
    else -> 0
}

/** Etiqueta visible: "Sin datos" de la regla se muestra como EN ESPERA (fuente en espera, no se afirma Verde). */
fun etiquetaNivel(nivel: String): String = if (nivel == "SIN_DATOS") "EN ESPERA" else nivel
data class Usuario(val correo: String, val nombre: String, val rol: String, val token: String)
data class Reporte(
    val id: Int, val categoria: String, val zona: String, val autor: String,
    val descripcion: String, val votos: Int, val estado: String, val ia: String
)
data class Solicitud(
    val id: Int, val titulo: String, val estado: String, val creadoPor: String,
    val detalleResumen: String = "", val medida: String = "", val horaMedida: String = "", val colorSugerido: String = "", val pesoEvidencia: String = "", val reporteOrigenId: Int = 0
)

fun colorNivel(nivel: String): Color = when (nivel) {
    "VERDE" -> Color(0xFF1B7A3D)
    "AMARILLA" -> Color(0xFFE6A817)
    "ROJA" -> Color(0xFFC62828)
    else -> Color(0xFF78909C) // SIN_DATOS / CARGANDO
}

/** Aviso inmediato dentro del teléfono (notificación local del sistema).
 *  No es FCM real a terceros: en esta etapa el aviso se muestra en la app
 *  del equipo y en la bandeja, y el envío masivo queda declarado futuro. */
fun notificar(ctx: Context, titulo: String, texto: String, idNotif: Int) {
    try {
        val nm = ctx.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        val canalId = "alertas_sede"
        if (Build.VERSION.SDK_INT >= 26) {
            nm.createNotificationChannel(
                NotificationChannel(canalId, "Alertas Alerta Sede", NotificationManager.IMPORTANCE_HIGH)
            )
        }
        val intent = Intent(ctx, MainActivity::class.java)
        val pi = PendingIntent.getActivity(
            ctx, idNotif, intent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )
        val n = NotificationCompat.Builder(ctx, canalId)
            .setSmallIcon(android.R.drawable.ic_dialog_alert)
            .setContentTitle(titulo)
            .setContentText(texto)
            .setStyle(NotificationCompat.BigTextStyle().bigText(texto))
            .setPriority(NotificationCompat.PRIORITY_HIGH)
            .setDefaults(NotificationCompat.DEFAULT_ALL)
            .setCategory(NotificationCompat.CATEGORY_MESSAGE)
            .setAutoCancel(true)
            .setContentIntent(pi)
            .build()
        nm.notify(idNotif, n)
    } catch (e: Exception) {
        // Sin permiso de notificaciones el aviso en pantalla de todos modos se muestra en la app.
    }
}

fun peticion(ruta: String, cuerpo: String? = null, token: String? = null, timeoutMs: Int = 20000): String {
    val conexion = URL(BASE_URL + ruta).openConnection() as HttpURLConnection
    conexion.connectTimeout = 8000
    conexion.readTimeout = timeoutMs
    if (token != null) conexion.setRequestProperty("Authorization", "Bearer $token")
    if (cuerpo != null) {
        conexion.requestMethod = "POST"
        conexion.doOutput = true
        conexion.setRequestProperty("Content-Type", "application/json")
        conexion.outputStream.use { it.write(cuerpo.toByteArray()) }
    }
    val codigo = conexion.responseCode
    val texto = (if (codigo < 400) conexion.inputStream else conexion.errorStream)
        .bufferedReader().use { it.readText() }
    conexion.disconnect()
    if (codigo >= 400) throw IllegalStateException("HTTP $codigo: $texto")
    return texto
}

/** POST a una URL absoluta (Worker IA en Cloudflare). Headers ANTES del body. */
fun peticionAbsoluta(url: String, cuerpo: String): String {
    val conexion = URL(url).openConnection() as HttpURLConnection
    conexion.connectTimeout = 15000
    conexion.readTimeout = 90000
    conexion.requestMethod = "POST"
    conexion.doOutput = true
    conexion.setRequestProperty("Content-Type", "application/json")
    conexion.setRequestProperty("User-Agent", "AlertaSedeAndroid/1.0")
    conexion.outputStream.use { it.write(cuerpo.toByteArray()) }
    val codigo = conexion.responseCode
    val texto = (if (codigo < 400) conexion.inputStream else conexion.errorStream)
        .bufferedReader().use { it.readText() }
    conexion.disconnect()
    if (codigo >= 400) throw IllegalStateException("HTTP $codigo: $texto")
    return texto
}

/** Descarga los bytes de la foto anonimizada guardada en el VPS para un reporte. */
fun peticionBytes(ruta: String): ByteArray {
    val conexion = URL(BASE_URL + ruta).openConnection() as HttpURLConnection
    conexion.connectTimeout = 8000
    conexion.readTimeout = 20000
    val codigo = conexion.responseCode
    val bytes = (if (codigo < 400) conexion.inputStream else conexion.errorStream).readBytes()
    conexion.disconnect()
    if (codigo >= 400) throw IllegalStateException("HTTP $codigo")
    return bytes
}

@Composable
fun FotoReporte(reporteId: Int) {
    var bmp by remember(reporteId) { mutableStateOf<Bitmap?>(null) }
    LaunchedEffect(reporteId) {
        try {
            withContext(Dispatchers.IO) {
                val bytes = peticionBytes("/api/reportes/$reporteId/imagen")
                bmp = BitmapFactory.decodeByteArray(bytes, 0, bytes.size)
            }
        } catch (e: Exception) {
            bmp = null // reporte de solo texto: sin foto, no se muestra nada
        }
    }
    if (bmp != null) {
        Image(
            bitmap = bmp!!.asImageBitmap(),
            contentDescription = "Foto anonimizada del reporte",
            modifier = Modifier.fillMaxWidth().height(180.dp).padding(top = 8.dp)
        )
    }
}

suspend fun loginApi(correo: String, clave: String): Usuario = withContext(Dispatchers.IO) {
    val cuerpo = JSONObject().put("correo", correo).put("clave", clave).toString()
    val raiz = JSONObject(peticion("/api/auth/login", cuerpo))
    val u = raiz.getJSONObject("usuario")
    Usuario(u.getString("correo"), u.getString("nombre"), u.getString("rol"), raiz.getString("token"))
}

suspend fun cargarSemaforo(): Pair<String, List<Pilar>> = withContext(Dispatchers.IO) {
    val raiz = JSONObject(peticion("/api/semaforo"))
    val nombres = mapOf(
        "pilar1_lluvia" to "1 · Lluvia",
        "pilar2_protestas" to "2 · Protestas",
        "pilar3_accidentes" to "3 · Accidentes",
        "pilar4_alertas_oficiales" to "4 · Alertas oficiales",
        "pilar5_reportes" to "5 · Reportes de alumnos"
    )
    val pilares = mutableListOf<Pilar>()
    val obj = raiz.optJSONObject("pilares")
    for ((clave, nombre) in nombres) {
        val p = obj?.optJSONObject(clave)
        if (p != null) {
            fun num(k: String): Double = p.optDouble(k, 0.0)
            fun fmt(v: Double): String = String.format(java.util.Locale.US, "%.1f", v)
            fun siNo(b: Boolean): String = if (b) "sí" else "no"
            val detalle = when (clave) {
                "pilar1_lluvia" -> buildString {
                    append("Intensidad ahora: ${fmt(num("intensidad_mm_h"))} mm/h · Acumulado 24 h: ${fmt(num("acum24_mm"))} mm")
                    if (p.has("proyeccion_3h_mm")) {
                        append(" · Proyección próximas 3 h: ${fmt(num("proyeccion_3h_mm"))} mm (prob. máx. ${num("proyeccion_prob_max").toInt()}%)")
                    }
                }
                "pilar2_protestas" -> "Noticias recientes: ${p.optInt("noticias_recientes")} · Reportes agrupados: ${p.optInt("reportes_agrupados")} · Confirmado por Operaciones: ${siNo(p.optBoolean("confirmacion_ops"))}"
                "pilar3_accidentes" -> "Noticias recientes: ${p.optInt("noticias_recientes")} · Medios distintos: ${p.optInt("medios_distintos")} · Reportes agrupados: ${p.optInt("reportes_agrupados")} · Confirmado por Operaciones: ${siNo(p.optBoolean("confirmacion_ops"))}"
                "pilar4_alertas_oficiales" -> "SENAPRED: ${if (p.isNull("senapred_nivel")) "sin alerta" else p.optString("senapred_nivel")} · GDACS relevantes: ${p.optInt("gdacs_relevantes")} · Corte confirmado: ${siNo(p.optBoolean("corte_confirmado"))} · Fuente actualizada hace ${fmt(num("edad_fuente_min"))} min"
                "pilar5_reportes" -> "Verificados vigentes: ${p.optInt("verificados_vigentes")} · Agrupados máx.: ${p.optInt("agrupados_max")} · Reportes hace ${fmt(num("edad_heartbeat_min"))} min"
                else -> ""
            }
            val crudaHora = p.optString("evaluated_at", "")
            val hora = if (crudaHora.contains("T")) {
                "Actualizado: ${crudaHora.substringBefore("T")} ${crudaHora.substringAfter("T").take(5)}"
            } else crudaHora
            pilares.add(
                Pilar(
                    nombre = nombre,
                    nivel = p.optString("nivel", "SIN_DATOS"),
                    motivo = p.optString("motivo", "Sin información"),
                    hora = hora,
                    detalle = detalle
                )
            )
        }
    }
    raiz.optString("nivel_global", "SIN_DATOS") to pilares
}

/** Distancia GPS -> sede (misma formula del servidor, solo para mostrarla al alumno). */
fun distanciaM(lat: Double, lng: Double): Double {
    val p1 = Math.toRadians(-33.5098); val p2 = Math.toRadians(lat)
    val dp = Math.toRadians(lat - (-33.5098)); val dl = Math.toRadians(lng - (-70.7574))
    val a = sin(dp / 2).pow(2) + cos(p1) * cos(p2) * sin(dl / 2).pow(2)
    return 6371000 * 2 * asin(sqrt(a))
}

suspend fun cargarReportes(modo: String = "recientes"): List<Reporte> = withContext(Dispatchers.IO) {
    val arr = JSONObject(peticion("/api/reportes?modo=$modo")).getJSONArray("reportes")
    List(arr.length()) { i ->
        val r = arr.getJSONObject(i)
        Reporte(
            r.getInt("id"), r.getString("categoria"), r.getString("zona_critica"),
            r.getString("usuario_alias"), r.getString("descripcion"),
            r.getInt("votos_confirmacion"), r.getString("estado"), r.getString("ia_estado")
        )
    }
}

suspend fun cargarAlertas(): List<Solicitud> = withContext(Dispatchers.IO) {
    val arr = JSONObject(peticion("/api/alertas")).getJSONArray("alertas")
    List(arr.length()) { i ->
        val a = arr.getJSONObject(i)
        val det = a.optJSONObject("detalle")
        val resumen = if (det != null) {
            val ch = det.optJSONObject("checklist")
            fun marca(clave: String) = if (ch != null && ch.optBoolean(clave)) "✓" else "✗"
            val origen = det.optInt("reporte_origen_id", 0)
            "Revisión Admin: Semáforo ${marca("semaforo")} · Reportes ${marca("reportes")} · " +
                "Oficiales ${marca("oficiales")} · Motivo ${marca("motivo")}" +
                if (origen > 0) " · Origen: reporte #$origen" else ""
        } else ""
        Solicitud(
            a.getInt("id"), a.getString("titulo"), a.getString("estado"),
            a.getString("creado_por"), resumen,
            if (a.isNull("medida")) "" else a.optString("medida", ""),
            if (a.isNull("hora_medida")) "" else a.optString("hora_medida", ""),
            det?.optString("color_sugerido", "") ?: "",
            det?.optString("peso_evidencia", "") ?: "",
            det?.optInt("reporte_origen_id", 0) ?: 0
        )
    }
}

/**
 * Inicio emulando la APP INACAP real (solo visual): el UNICO elemento funcional
 * es "Alerta Incidencia", que abre la pantalla de subir el reporte.
 * Nombre generico "Alumno" (sin datos personales reales en el prototipo).
 */
@Composable
fun HomeInacap(onAlerta: () -> Unit) {
    Column(verticalArrangement = Arrangement.spacedBy(14.dp)) {
        // Barra superior negra
        Row(
            modifier = Modifier.fillMaxWidth().background(Color.Black).padding(horizontal = 16.dp, vertical = 10.dp),
            horizontalArrangement = Arrangement.SpaceBetween
        ) {
            Text("⚙️", color = Color.White, fontSize = 18.sp)
            Text("APP INACAP", color = Color.White, fontSize = 17.sp)
            Row(horizontalArrangement = Arrangement.spacedBy(16.dp)) {
                Text("🔍", fontSize = 20.sp)
                Text("🔔", fontSize = 20.sp)
            }
        }

        Text("Mis Cursos", fontSize = 18.sp)
        Row(
            modifier = Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()),
            horizontalArrangement = Arrangement.spacedBy(12.dp)
        ) {
            val cursos = listOf(
                Triple("Aplicaciones Móviles", "5,5", "80%"),
                Triple("Ingeniería de Software", "6,0", "85%"),
                Triple("Bases de Datos", "5,0", "75%")
            )
            for ((nombre, nota, asis) in cursos) {
                Card(
                    modifier = Modifier.width(172.dp),
                    colors = CardDefaults.cardColors(containerColor = Color(0xFFEAF1F8))
                ) {
                    Row(modifier = Modifier.fillMaxWidth().padding(12.dp)) {
                        Box(
                            modifier = Modifier
                                .width(4.dp)
                                .height(44.dp)
                                .background(Color(0xFF5B8DC9), RoundedCornerShape(4.dp))
                        )
                        Column(modifier = Modifier.padding(start = 8.dp)) {
                            Text(nombre, fontSize = 13.sp, maxLines = 2)
                            Text(nota, fontSize = 24.sp, color = Color(0xFF2F6FBE))
                            Text("● Asistencia: $asis", fontSize = 11.sp)
                        }
                    }
                }
            }
        }

        // Segmentado Horario / Próximas Evaluaciones + tarjeta del día
        Card(modifier = Modifier.fillMaxWidth()) {
            Column(modifier = Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                Row(modifier = Modifier.fillMaxWidth()) {
                    Box(
                        modifier = Modifier.weight(1f).background(Color(0xFF2F6FBE), RoundedCornerShape(8.dp))
                            .padding(vertical = 9.dp),
                        contentAlignment = androidx.compose.ui.Alignment.Center
                    ) { Text("Horario", color = Color.White, fontSize = 14.sp) }
                    Box(
                        modifier = Modifier.weight(1f).padding(vertical = 9.dp),
                        contentAlignment = androidx.compose.ui.Alignment.Center
                    ) { Text("Próximas Evaluaciones", fontSize = 14.sp, maxLines = 1) }
                }
                Row(
                    modifier = Modifier.fillMaxWidth().background(Color(0xFFF6D9E2), RoundedCornerShape(12.dp))
                        .padding(16.dp),
                    horizontalArrangement = Arrangement.SpaceBetween
                ) {
                    val hoy = java.time.LocalDate.now()
                    val dias = listOf("Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo")
                    val meses = listOf("ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic")
                    Column {
                        Text(dias[hoy.dayOfWeek.value - 1], color = Color(0xFFB03060), fontSize = 13.sp)
                        Text("${hoy.dayOfMonth} ${meses[hoy.monthValue - 1]}.", fontSize = 21.sp)
                    }
                    Row(verticalAlignment = androidx.compose.ui.Alignment.CenterVertically) {
                        Text("☁️ 20° / 11°", fontSize = 17.sp)
                        Text("  →", fontSize = 20.sp, color = Color(0xFFC2185B))
                    }
                }
                Text("Sin Clases", modifier = Modifier.fillMaxWidth().padding(top = 4.dp), fontSize = 16.sp)
            }
        }

        Text("Accesos Directos", fontSize = 18.sp)
        // Fila ancha como la app real: Mail y Mi Trayectoria.
        Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(10.dp)) {
            for ((icono, etiqueta, tinte) in listOf(
                Triple("✉️", "INACAP Mail", Color(0xFFE3E8FF)),
                Triple("📈", "Mi Trayectoria", Color(0xFFFDEBD2))
            )) {
                Card(
                    modifier = Modifier.weight(1f),
                    shape = RoundedCornerShape(24.dp),
                    colors = CardDefaults.cardColors(containerColor = Color.White)
                ) {
                    Row(
                        modifier = Modifier.padding(horizontal = 12.dp, vertical = 12.dp),
                        verticalAlignment = androidx.compose.ui.Alignment.CenterVertically
                    ) {
                        Box(
                            modifier = Modifier.background(tinte, CircleShape).padding(9.dp)
                        ) { Text(icono, fontSize = 19.sp) }
                        Text(etiqueta, fontSize = 13.sp, modifier = Modifier.padding(start = 8.dp), maxLines = 1)
                    }
                }
            }
        }
        // Alerta Incidencia: UN icono chico mas, discreto (decision del alumno:
        // un boton rojo grande invita a apretarlo por broma).
        val accesos = listOf(
            "🚨" to "Alerta Incidencia",
            "📺" to "Ambiente de Aprendizaje", "✨" to "EstudIA",
            "📅" to "Horario", "🪪" to "Credencial Virtual",
            "📄" to "Certificados", "🏛️" to "Malla Curricular",
            "🏢" to "DAE", "🏫" to "Mi Sede"
        )
        accesos.chunked(4).forEach { fila ->
            Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                for ((icono, etiqueta) in fila) {
                    val esAlerta = etiqueta == "Alerta Incidencia"
                    Card(
                        modifier = Modifier.weight(1f).height(92.dp),
                        onClick = { if (esAlerta) onAlerta() },
                        colors = CardDefaults.cardColors(containerColor = Color.White)
                    ) {
                        Column(
                            modifier = Modifier
                                .fillMaxSize()
                                .background(Color(0xFFF4F4F4))
                                .padding(vertical = 8.dp, horizontal = 4.dp),
                            horizontalAlignment = androidx.compose.ui.Alignment.CenterHorizontally,
                            verticalArrangement = Arrangement.Center
                        ) {
                            Text(icono, fontSize = 22.sp)
                            Text(etiqueta, fontSize = 10.sp, maxLines = 2, textAlign = TextAlign.Center)
                        }
                    }
                }
                // Relleno para que la ultima fila incompleta no estire sus tarjetas
                repeat(4 - fila.size) { Spacer(modifier = Modifier.weight(1f)) }
            }
        }

        // Barra inferior (solo visual; Inicio activa)
        Card(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(28.dp)
        ) {
            Row(
                modifier = Modifier.fillMaxWidth().padding(vertical = 10.dp),
                horizontalArrangement = Arrangement.SpaceEvenly
            ) {
                Column(horizontalAlignment = androidx.compose.ui.Alignment.CenterHorizontally) {
                    Box(
                        modifier = Modifier.background(Color(0xFFE3EEF9), CircleShape).padding(8.dp)
                    ) { Text("🏠", fontSize = 19.sp) }
                    Text("Inicio", fontSize = 11.sp, color = Color(0xFF2F6FBE))
                }
                Column(horizontalAlignment = androidx.compose.ui.Alignment.CenterHorizontally) {
                    Text("📚", fontSize = 20.sp); Text("Cursos", fontSize = 11.sp)
                }
                Column(horizontalAlignment = androidx.compose.ui.Alignment.CenterHorizontally) {
                    Text("🗂️", fontSize = 20.sp); Text("Mi Trayect…", fontSize = 11.sp)
                }
                Column(horizontalAlignment = androidx.compose.ui.Alignment.CenterHorizontally) {
                    Text("📋", fontSize = 20.sp); Text("Servicios", fontSize = 11.sp)
                }
                Column(horizontalAlignment = androidx.compose.ui.Alignment.CenterHorizontally) {
                    Text("👤", fontSize = 20.sp); Text("Alumno", fontSize = 11.sp)
                }
            }
        }
        // Sin texto de prueba al pie: la franja superior ya lo declara.
    }
}

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            // Escala de letra levemente menor: en pantallas con zoom grande todo cuadra.
            CompositionLocalProvider(
                LocalDensity provides Density(LocalDensity.current.density, 0.70f)
            ) {
                AlertaSedeTheme {
                    Scaffold(modifier = Modifier.fillMaxSize()) { innerPadding ->
                        PantallaSemaforo(modifier = Modifier.padding(innerPadding))
                    }
                }
            }
        }
    }
}

@Composable
fun PantallaSemaforo(modifier: Modifier = Modifier) {
    var usuario by remember { mutableStateOf<Usuario?>(null) }
    var correo by remember { mutableStateOf("alumno1@correoinacap.cl") }
    var clave by remember { mutableStateOf("demo1234") }
    var errorLogin by remember { mutableStateOf<String?>(null) }
    var global by remember { mutableStateOf("CARGANDO") }
    var pilares by remember { mutableStateOf<List<Pilar>>(emptyList()) }
    var reportes by remember { mutableStateOf<List<Reporte>>(emptyList()) }
    var historial by remember { mutableStateOf<List<Reporte>>(emptyList()) }
    var latActual by remember { mutableStateOf<Double?>(null) }
    var lngActual by remember { mutableStateOf<Double?>(null) }
    var alertas by remember { mutableStateOf<List<Solicitud>>(emptyList()) }
    var error by remember { mutableStateOf<String?>(null) }
    var aviso by remember { mutableStateOf<String?>(null) }
    var pushSimTitulo by remember { mutableStateOf<String?>(null) }
    var pushSimTexto by remember { mutableStateOf<String?>(null) }
    var categoria by remember { mutableStateOf("BARRICADA_PROTESTA") }
    var zona by remember { mutableStateOf("PAJARITOS") }
    var descripcion by remember { mutableStateOf("") }
    var tituloAlerta by remember { mutableStateOf("") }
    var mensajeAlerta by remember { mutableStateOf("") }
    var revSemaforo by remember { mutableStateOf(false) }
    var revReportes by remember { mutableStateOf(false) }
    var revOficiales by remember { mutableStateOf(false) }
    var revVicePilar by remember { mutableStateOf(false) }
    var revViceFoto by remember { mutableStateOf(false) }
    var revViceOficiales by remember { mutableStateOf(false) }
    var reporteSelId by remember { mutableStateOf<Int?>(null) }
    var medidaAlerta by remember { mutableStateOf("") }
    var horaAlerta by remember { mutableStateOf("") }
    var colorAlerta by remember { mutableStateOf("AMARILLA") }
    var pilarSel by remember { mutableStateOf<String?>(null) }
    var buscandoNoticias by remember { mutableStateOf(false) }
    var pendientesPrev by remember { mutableStateOf<Int?>(null) }
    var autorizadaPrevId by remember { mutableStateOf<Int?>(null) }
    var analizandoFoto by remember { mutableStateOf(false) }
    var resultadoAnalisis by remember { mutableStateOf<String?>(null) }
    var pantallaReporte by remember { mutableStateOf(false) }
    var pestana by remember { mutableStateOf(0) } // 0 Semáforo · 1 Reportes · 2 Panel (staff)
    var fotoBitmap by remember { mutableStateOf<Bitmap?>(null) }
    var fotoB64 by remember { mutableStateOf<String?>(null) }
    val contexto = LocalContext.current
    fun obtenerUbicacion() {
        try {
            val lm = contexto.getSystemService(Context.LOCATION_SERVICE) as LocationManager
            val loc = lm.getLastKnownLocation(LocationManager.GPS_PROVIDER)
                ?: lm.getLastKnownLocation(LocationManager.NETWORK_PROVIDER)
            if (loc != null) { latActual = loc.latitude; lngActual = loc.longitude }
        } catch (e: Exception) { /* sin GPS: se usa ubicacion de prueba */ }
    }
    val lanzadorPermiso = rememberLauncherForActivityResult(
        ActivityResultContracts.RequestPermission()
    ) { ok -> if (ok) obtenerUbicacion() }
    val lanzadorCamara = rememberLauncherForActivityResult(
        ActivityResultContracts.TakePicturePreview()
    ) { bmp: Bitmap? ->
        if (bmp != null) {
            fotoBitmap = bmp
            val baos = ByteArrayOutputStream()
            bmp.compress(Bitmap.CompressFormat.JPEG, 80, baos)
            fotoB64 = Base64.encodeToString(baos.toByteArray(), Base64.NO_WRAP)
        }
    }
    val lanzadorNoti = rememberLauncherForActivityResult(
        ActivityResultContracts.RequestPermission()
    ) { /* permiso concedido o denegado: el aviso en pantalla se muestra igual */ }
    val alcance = rememberCoroutineScope()

    fun cargarTodo() {
        alcance.launch {
            error = null
            try {
                val (g, lista) = cargarSemaforo(); global = g; pilares = lista
                if (pilarSel == null) {
                    pilarSel = lista.maxByOrNull { ordenNivel(it.nivel) }?.nombre
                }
                reportes = cargarReportes("recientes")
                historial = cargarReportes("historial")
                val listaAlertas = cargarAlertas()
                alertas = listaAlertas
                // Aviso inmediato en el teléfono cuando llega algo nuevo para este rol.
                val rol = usuario?.rol
                if (rol == "VICERRECTOR") {
                    val pend = listaAlertas.count { it.estado == "PENDIENTE_VICERRECTOR" }
                    val prev = pendientesPrev
                    if (prev != null && pend > prev) {
                        notificar(contexto, "Nueva solicitud de alerta", "Tienes $pend solicitud(es) pendiente(s) de autorización.", 1001)
                    }
                    pendientesPrev = pend
                } else if (rol == "ADMIN_SEDE") {
                    val ultimaAut = listaAlertas.filter { it.estado == "AUTORIZADA" }.maxByOrNull { it.id }
                    val prevId = autorizadaPrevId
                    if (prevId != null && ultimaAut != null && ultimaAut.id > prevId) {
                        notificar(contexto, "Alerta autorizada", "La alerta #${ultimaAut.id} fue autorizada por el Vicerrector.", 1002)
                    }
                    if (ultimaAut != null) autorizadaPrevId = ultimaAut.id
                }
            } catch (e: Exception) {
                error = "Sin conexión con la API: ${e.message}"
            }
        }
    }

    LaunchedEffect(usuario) {
        if (usuario != null) {
            cargarTodo()
            val u0 = usuario!!
            if (u0.rol != "ESTUDIANTE" && Build.VERSION.SDK_INT >= 33 &&
                ContextCompat.checkSelfPermission(contexto, Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED
            ) {
                lanzadorNoti.launch(Manifest.permission.POST_NOTIFICATIONS)
            }
            // Refresco cada 30 s para staff: así el aviso "cae solo" sin tocar Actualizar.
            while (true) {
                delay(30000)
                cargarTodo()
            }
        }
    }

    Column(modifier = modifier.fillMaxSize()) {
        // Franja superior de prueba a TODO el ancho (fuera de la columna con margenes).
        if (usuario != null) {
            Row(
                modifier = Modifier.fillMaxWidth().background(Color.Black)
                    .padding(horizontal = 14.dp, vertical = 4.dp),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = androidx.compose.ui.Alignment.CenterVertically
            ) {
                Text("INTERFAZ EMULADA · PRUEBA", color = Color.White, fontSize = 10.sp, fontWeight = FontWeight.Bold)
                Button(
                    onClick = { usuario = null; pilares = emptyList(); reportes = emptyList(); historial = emptyList(); global = "CARGANDO"; pendientesPrev = null; autorizadaPrevId = null },
                    colors = ButtonDefaults.buttonColors(containerColor = Color.White, contentColor = Color.Black),
                    contentPadding = PaddingValues(horizontal = 8.dp, vertical = 2.dp)
                ) { Text("Cerrar sesión", fontSize = 9.sp) }
            }
        }
    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        if (usuario == null) {
            Text("Alerta Sede · Maipú", fontSize = 18.sp, fontWeight = FontWeight.Bold)
        }

        if (usuario == null) {
            Text("Ingreso con cuenta demo institucional", fontSize = 14.sp, color = Color.Gray)
            OutlinedTextField(
                value = correo, onValueChange = { correo = it },
                label = { Text("Correo @correoinacap.cl") }, modifier = Modifier.fillMaxWidth()
            )
            OutlinedTextField(
                value = clave, onValueChange = { clave = it },
                label = { Text("Clave demo") }, modifier = Modifier.fillMaxWidth()
            )
            if (errorLogin != null) Text(errorLogin!!, color = Color(0xFFC62828))
            Button(
                onClick = {
                    alcance.launch {
                        errorLogin = null
                        try { usuario = loginApi(correo.trim(), clave) }
                        catch (e: Exception) { errorLogin = "No se pudo ingresar: ${e.message}" }
                    }
                },
                modifier = Modifier.fillMaxWidth()
            ) { Text("Entrar") }
            Text(
                "Cuentas demo: alumno1…alumno5@, admin@ y vicerrector@correoinacap.cl · clave demo1234",
                fontSize = 12.sp, color = Color.Gray
            )
            return@Column
        }

        val u = usuario!!
        if (!(u.rol == "ESTUDIANTE" && pantallaReporte)) {
            Text("${u.correo} · ${u.rol}", fontSize = 11.sp, color = Color.Gray)
        }

        // (La franja INTERFAZ EMULADA vive arriba de esta columna, a todo el ancho.)

        // Barra negra + pestañas cortas para Admin/Vicerrector (misma piel INACAP, sin scroll infinito).
        if (u.rol != "ESTUDIANTE") {
            Row(
                modifier = Modifier.fillMaxWidth().background(Color.Black).padding(horizontal = 16.dp, vertical = 10.dp),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                Text("⚙️", color = Color.White, fontSize = 18.sp)
                Text("APP INACAP", color = Color.White, fontSize = 17.sp)
                Row(horizontalArrangement = Arrangement.spacedBy(16.dp)) {
                    Text("🔍", fontSize = 18.sp)
                    Text("🔔", fontSize = 18.sp)
                }
            }
            Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                val pendVice = if (u.rol == "VICERRECTOR") alertas.count { it.estado == "PENDIENTE_VICERRECTOR" } else 0
                val pestanas = listOf(
                    "Semáforo",
                    "Reportes",
                    if (u.rol == "ADMIN_SEDE") "Alertas" else if (pendVice > 0) "Solicitudes ($pendVice)" else "Solicitudes"
                )
                pestanas.forEachIndexed { i, etiqueta ->
                    if (pestana == i) {
                        Button(onClick = { pestana = i }, modifier = Modifier.weight(1f)) { Text(etiqueta, fontSize = 12.sp) }
                    } else {
                        OutlinedButton(
                            onClick = { pestana = i },
                            modifier = Modifier.weight(1f),
                            colors = ButtonDefaults.outlinedButtonColors(
                                containerColor = if (i == 2 && pendVice > 0) Color(0xFFFFF3CD) else Color(0xFFEEF3FA),
                                contentColor = if (i == 2 && pendVice > 0) Color(0xFF8D6E00) else Color(0xFF1C1B1F)
                            )
                        ) { Text(etiqueta, fontSize = 12.sp, fontWeight = if (i == 2 && pendVice > 0) FontWeight.Bold else FontWeight.Normal) }
                    }
                }
            }
        }

        // El ESTUDIANTE no ve el semáforo: su unico acceso es subir reportes (decision del alumno).
        if (u.rol != "ESTUDIANTE" && pestana == 0) {
        Text("Semáforo en vivo desde el servidor", fontSize = 14.sp, color = Color.Gray)
        if (u.rol == "VICERRECTOR") {
            val nPendSem = alertas.count { it.estado == "PENDIENTE_VICERRECTOR" }
            if (nPendSem > 0) {
                Card(
                    modifier = Modifier.fillMaxWidth(),
                    colors = CardDefaults.cardColors(containerColor = Color(0xFFFFF8E1))
                ) {
                    Column(modifier = Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                        Text("🔔 El Administrador te envió $nPendSem solicitud(es) para autorizar.", fontSize = 13.sp, fontWeight = FontWeight.SemiBold, color = Color(0xFF8D6E00))
                        Button(onClick = { pestana = 2 }, modifier = Modifier.fillMaxWidth()) { Text("Ver solicitudes y autorizar con huella") }
                    }
                }
            }
        }
        Card(
            modifier = Modifier.fillMaxWidth(),
            onClick = { pilarSel = pilares.maxByOrNull { ordenNivel(it.nivel) }?.nombre }
        ) {
            Column(
                modifier = Modifier.fillMaxWidth().background(colorNivel(global)).padding(18.dp)
            ) {
                Text("NIVEL GLOBAL", color = Color.White, fontSize = 13.sp)
                Text(etiquetaNivel(global), color = Color.White, fontSize = 34.sp)
                Text("Toca para ver por qué está en ${etiquetaNivel(global)}", color = Color.White, fontSize = 12.sp)
            }
        }
        Button(onClick = { cargarTodo() }, modifier = Modifier.fillMaxWidth()) { Text("Actualizar") }
        if (u.rol == "ADMIN_SEDE") {
            OutlinedButton(
                enabled = !buscandoNoticias,
                onClick = {
                    buscandoNoticias = true
                    alcance.launch {
                        try {
                            val respTxt = withContext(Dispatchers.IO) {
                                peticion("/api/noticias/buscar", JSONObject().put("forzar", true).toString(), u.token, 90000)
                            }
                            val r = JSONObject(respTxt)
                            aviso = "Búsqueda <3 km lista: ${r.optInt("nuevas")} noticias nuevas (${r.optInt("cerca_km")} cerca de hitos críticos). Semáforo actualizado."
                            cargarTodo()
                        } catch (e: Exception) {
                            error = "No se pudo buscar noticias: ${e.message}"
                        }
                        buscandoNoticias = false
                    }
                },
                modifier = Modifier.fillMaxWidth()
            ) { Text(if (buscandoNoticias) "Buscando noticias cerca de la sede…" else "🔍 Buscar noticias e incidencias < 3 km") }
            Text("Refresca ahora las fuentes de Protestas/Accidentes por hitos críticos (Pajaritos, Metro Bueras, Vespucio).", fontSize = 11.sp, color = Color.Gray)
        }

        val sel = pilares.firstOrNull { it.nombre == pilarSel }
            ?: pilares.maxByOrNull { ordenNivel(it.nivel) }
        if (sel != null) {
            Card(
                modifier = Modifier.fillMaxWidth(),
                colors = CardDefaults.cardColors(
                    containerColor = when (sel.nivel) {
                        "ROJA" -> Color(0xFFFFEBEE)
                        "AMARILLA" -> Color(0xFFFFF8E1)
                        "SIN_DATOS" -> Color(0xFFECEFF1)
                        else -> Color(0xFFE8F5E9)
                    }
                )
            ) {
                Column(modifier = Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    Text(
                        if (sel.nivel == global) "¿Por qué está en ${etiquetaNivel(global)}? — manda ${sel.nombre}"
                        else "Detalle de ${sel.nombre} (el global sigue en $global)",
                        fontSize = 15.sp, fontWeight = FontWeight.Bold
                    )
                    Text("${sel.nombre} · ${etiquetaNivel(sel.nivel)}", fontSize = 13.sp, fontWeight = FontWeight.SemiBold, color = colorNivel(sel.nivel))
                    Text(sel.motivo, fontSize = 14.sp)
                    if (sel.detalle.isNotEmpty()) Text(sel.detalle, fontSize = 12.sp, color = Color.Gray)
                    if (sel.hora.isNotEmpty()) Text(sel.hora, fontSize = 11.sp, color = Color.Gray)
                    OutlinedButton(onClick = { pestana = 1 }) { Text("Ver reportes relacionados") }
                }
            }
        }
        Text("Toca un pilar para ver su detalle.", fontSize = 12.sp, color = Color.Gray)

        for (pilar in pilares) {
            val esSel = pilar.nombre == pilarSel
            Card(
                modifier = Modifier.fillMaxWidth(),
                onClick = { pilarSel = pilar.nombre },
                colors = CardDefaults.cardColors(containerColor = if (esSel) Color(0xFFEAF1F8) else Color.White)
            ) {
                Column(modifier = Modifier.padding(14.dp)) {
                    Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                        Text(pilar.nombre, fontSize = 17.sp, fontWeight = if (esSel) FontWeight.Bold else FontWeight.Normal)
                        Text(
                            etiquetaNivel(pilar.nivel), color = Color.White,
                            modifier = Modifier.background(colorNivel(pilar.nivel), RoundedCornerShape(8.dp))
                                .padding(horizontal = 10.dp, vertical = 3.dp)
                        )
                    }
                    Text(pilar.motivo, fontSize = 14.sp, modifier = Modifier.padding(top = 6.dp))
                    if (pilar.hora.isNotEmpty()) Text(pilar.hora, fontSize = 11.sp, color = Color.Gray)
                }
            }
        }

        } // fin semaforo (solo Admin/Vicerrector)

        // Avisos visibles para TODOS los roles (incluido el estudiante)
        if (error != null) Text(error!!, color = Color(0xFFC62828))
        if (aviso != null) Text(aviso!!, color = Color(0xFF1B7A3D))
        if (pushSimTitulo != null) {
            Spacer(Modifier.height(8.dp))
            Card(modifier = Modifier.fillMaxWidth(), colors = CardDefaults.cardColors(containerColor = Color(0xFFEAF1FB))) {
                Column(modifier = Modifier.padding(12.dp)) {
                    Text("🔔 AlertaSede · ahora", fontSize = 12.sp, color = Color.Gray)
                    Text(pushSimTitulo!!, fontSize = 15.sp, fontWeight = FontWeight.SemiBold)
                    Text(pushSimTexto ?: "", fontSize = 13.sp)
                    Text("EMULACIÓN LOCAL en este teléfono: así llegaría el push. El envío masivo FCM a la comunidad es la etapa siguiente (Sección 7.1.1).", fontSize = 11.sp, color = Color(0xFF8D6E00))
                    OutlinedButton(onClick = { pushSimTitulo = null; pushSimTexto = null }) { Text("Cerrar simulación") }
                }
            }
            Spacer(Modifier.height(8.dp))
        }

        // ---------- Estudiantes: inicio tipo APP INACAP; solo funciona Alerta Incidencia ----------
        if (u.rol == "ESTUDIANTE" && !pantallaReporte) {
            HomeInacap(onAlerta = { pantallaReporte = true })
            return@Column
        }
        if (u.rol == "ESTUDIANTE" && pantallaReporte) {
            Row(
                modifier = Modifier.fillMaxWidth().background(Color.Black)
                    .padding(horizontal = 12.dp, vertical = 10.dp),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = androidx.compose.ui.Alignment.CenterVertically
            ) {
                Text(
                    "←", color = Color.White, fontSize = 20.sp,
                    modifier = Modifier.clickable { pantallaReporte = false }.padding(6.dp)
                )
                Text("APP INACAP", color = Color.White, fontSize = 16.sp, fontWeight = FontWeight.SemiBold)
                Text("🚨", fontSize = 18.sp)
            }
            Text("Alertar incidencia", fontSize = 18.sp, fontWeight = FontWeight.SemiBold)
            Text(
                "Cuéntanos qué pasa. Alerta Sede verifica la foto antes de enviarla.",
                fontSize = 12.sp, color = Color.Gray
            )
        } else if (u.rol != "ESTUDIANTE" && pestana == 1) {
            Text("Reportes de la comunidad", fontSize = 20.sp)
        }
        if (u.rol == "ESTUDIANTE" && pantallaReporte) {
            Text("Categoría:", fontSize = 13.sp, color = Color.Gray)
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                for ((cat, etiqueta) in listOf(
                    "BARRICADA_PROTESTA" to "BARRICADA",
                    "ACCIDENTE_VESPUCIO" to "ACCIDENTE",
                    "ANEGAMIENTO" to "ANEGAMIENTO"
                )) {
                    Button(
                        onClick = { categoria = cat },
                        modifier = Modifier.weight(1f),
                        contentPadding = PaddingValues(horizontal = 6.dp, vertical = 8.dp),
                        colors = ButtonDefaults.buttonColors(
                            containerColor = if (categoria == cat) Color(0xFF2F6FBE) else Color(0xFFEEF3FA),
                            contentColor = if (categoria == cat) Color.White else Color(0xFF1C1B1F)
                        )
                    ) {
                        Text(if (categoria == cat) "● $etiqueta" else etiqueta, fontSize = 11.sp, maxLines = 1)
                    }
                }
            }
            OutlinedTextField(value = zona, onValueChange = { zona = it },
                label = { Text("Zona crítica") }, modifier = Modifier.fillMaxWidth())
            OutlinedTextField(value = descripcion, onValueChange = { descripcion = it },
                label = { Text("Descripción del incidente") }, modifier = Modifier.fillMaxWidth())
            if (fotoBitmap != null) {
                Image(
                    bitmap = fotoBitmap!!.asImageBitmap(),
                    contentDescription = "Foto del incidente",
                    modifier = Modifier.fillMaxWidth().height(180.dp)
                )
            }
            OutlinedButton(
                onClick = { lanzadorCamara.launch(null) },
                modifier = Modifier.fillMaxWidth(),
                colors = ButtonDefaults.outlinedButtonColors(
                    containerColor = Color(0xFFEEF3FA), contentColor = Color(0xFF1C1B1F)
                )
            ) { Text(if (fotoB64 == null) "Tomar foto (cámara)" else "Tomar otra foto") }
            OutlinedButton(
                onClick = {
                    if (ContextCompat.checkSelfPermission(contexto, Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED) {
                        obtenerUbicacion()
                    } else {
                        lanzadorPermiso.launch(Manifest.permission.ACCESS_FINE_LOCATION)
                    }
                },
                modifier = Modifier.fillMaxWidth(),
                colors = ButtonDefaults.outlinedButtonColors(
                    containerColor = Color(0xFFEEF3FA), contentColor = Color(0xFF1C1B1F)
                )
            ) { Text("Usar mi ubicación (GPS)") }
            if (latActual != null && lngActual != null) {
                Text(
                    String.format("Distancia a la sede: %.1f km", distanciaM(latActual!!, lngActual!!) / 1000),
                    fontSize = 13.sp, color = Color.Gray
                )
            } else {
                Text("Sin GPS aún: se usará ubicación de prueba (Pajaritos).", fontSize = 12.sp, color = Color.Gray)
            }
            Text(
                "Alerta Sede verifica antes de enviar: foto tomada con la cámara · a menos de 9 km de la sede · coincide con lo declarado · no reutilizada. Si algo falla, el reporte no se envía.",
                fontSize = 12.sp, color = Color.Gray
            )
            if (analizandoFoto) {
                Text("Analizando tu foto...", fontSize = 13.sp, color = Color(0xFF2F6FBE))
            }
            Button(
                enabled = fotoB64 != null && descripcion.isNotBlank() && !analizandoFoto,
                onClick = {
                    alcance.launch {
                        try {
                            analizandoFoto = true
                            resultadoAnalisis = null
                            var textoAviso = "Reporte enviado. Queda EN_VALIDACION (IA: PENDIENTE)."
                            withContext(Dispatchers.IO) {
                                val cuerpo = JSONObject()
                                    .put("categoria", categoria)
                                    .put("descripcion", descripcion)
                                    .put("zona_critica", zona.uppercase())
                                    .put("latitud", latActual ?: -33.5167)
                                    .put("longitud", lngActual ?: -70.7633)
                                val b64 = fotoB64
                                if (b64 != null) {
                                    // 1) Worker IA (Cloudflare) verifica la foto ANTES de enviarla como prueba.
                                    val verifTexto = peticionAbsoluta(
                                        "https://alerta-sede-ia.alexispferrada.workers.dev/verificar-foto",
                                        JSONObject()
                                            .put("imagen_base64", b64)
                                            .put("categoria", categoria)
                                            .put("descripcion", descripcion)
                                            .toString()
                                    )
                                    val verif = JSONObject(verifTexto)
                                    val veredicto = verif.optString("veredicto")
                                    val confianza = verif.optDouble("confianza")
                                    val motivo = verif.optString("motivo")
                                    if (veredicto == "RECHAZADA" || veredicto == "EN_REVISION") {
                                        resultadoAnalisis = "Foto no válida: $motivo. Enviala de nuevo con una foto más clara del incidente."
                                        analizandoFoto = false
                                        return@withContext
                                    }
                                    cuerpo.put("imagen_base64", b64).put("verificacion", verif)
                                    textoAviso = "Alerta Sede validó la foto (confianza $confianza): guardada anonimizada en el VPS."
                                    resultadoAnalisis = "Foto aceptada (confianza $confianza). Se enviará el reporte."
                                }
                                peticion("/api/reportes", cuerpo.toString(), u.token)
                            }
                            analizandoFoto = false
                            if (resultadoAnalisis == null || resultadoAnalisis!!.startsWith("Foto aceptada")) {
                                aviso = textoAviso
                                descripcion = ""
                                fotoBitmap = null
                                fotoB64 = null
                                cargarTodo()
                            }
                        } catch (e: Exception) {
                            analizandoFoto = false
                            resultadoAnalisis = "Error: ${e.message}"
                        }
                    }
                },
                modifier = Modifier.fillMaxWidth()
            ) { Text("Enviar reporte") }
            if (analizandoFoto) {
                Card(modifier = Modifier.fillMaxWidth().padding(vertical = 8.dp)) {
                    Column(modifier = Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                        Text("Analizando tu foto...", fontSize = 15.sp, fontWeight = FontWeight.SemiBold, color = Color(0xFF2F6FBE))
                        Text("Alerta Sede verifica que la imagen coincida con lo declarado.", fontSize = 12.sp, color = Color.Gray)
                    }
                }
            } else if (resultadoAnalisis != null) {
                Card(
                    modifier = Modifier.fillMaxWidth().padding(vertical = 8.dp),
                    colors = CardDefaults.cardColors(
                        containerColor = if (resultadoAnalisis!!.startsWith("Foto aceptada")) Color(0xFFE8F5E9) else Color(0xFFFFEBEE)
                    )
                ) {
                    Column(modifier = Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                        Text(
                            if (resultadoAnalisis!!.startsWith("Foto aceptada")) "✓ Foto aceptada" else "✗ Foto no válida",
                            fontSize = 16.sp, fontWeight = FontWeight.Bold,
                            color = if (resultadoAnalisis!!.startsWith("Foto aceptada")) Color(0xFF1B7A3D) else Color(0xFFC62828)
                        )
                        Text(resultadoAnalisis!!, fontSize = 13.sp, color = Color(0xFF1C1B1F))
                    }
                }
            }
        }

        if (u.rol != "ESTUDIANTE" && pestana == 1) {
        Text("Últimas 24 horas", fontSize = 15.sp)
        if (reportes.isEmpty()) Text("Sin reportes en las últimas 24 h.", fontSize = 13.sp, color = Color.Gray)
        for (r in reportes) {
            Card(modifier = Modifier.fillMaxWidth()) {
                Column(modifier = Modifier.padding(14.dp)) {
                    Text("#${r.id} · ${r.categoria} · ${r.zona}", fontSize = 15.sp)
                    Text(r.descripcion, fontSize = 13.sp)
                    FotoReporte(r.id)
                    Text("Autor: ${r.autor} · IA: ${r.ia} · Estado: ${r.estado}", fontSize = 12.sp, color = Color.Gray)
                    Text("Confirmaciones: ${r.votos}", fontSize = 13.sp)
                    // Sin boton votar: este feed es de supervision (solo lectura).
                    // Votar es accion de la comunidad de alumnos (API), no del staff.
                }
            }
        }

        Text("Historial (+24 h)", fontSize = 15.sp, modifier = Modifier.padding(top = 8.dp))
        if (historial.isEmpty()) Text("Sin historial.", fontSize = 13.sp, color = Color.Gray)
        for (r in historial) {
            Card(modifier = Modifier.fillMaxWidth()) {
                Column(modifier = Modifier.padding(14.dp)) {
                    Text("#${r.id} · ${r.categoria} · ${r.zona}", fontSize = 15.sp)
                    Text(r.descripcion, fontSize = 13.sp)
                    FotoReporte(r.id)
                    Text("Autor: ${r.autor} · IA: ${r.ia} · Estado: ${r.estado}", fontSize = 12.sp, color = Color.Gray)
                    Text("Confirmaciones: ${r.votos}", fontSize = 13.sp)
                }
            }
        }
        } // fin lista de reportes (feed solo Admin/Vicerrector)

        // ---------- Panel Admin: Botón 1 + SENAPRED manual ----------
        if (u.rol == "ADMIN_SEDE" && pestana == 2) {
            Text("Panel Administrador (Botón 1)", fontSize = 20.sp)
            Text(
                "Eleva la solicitud al Vicerrector. Todavía NO se avisa a nadie.",
                fontSize = 13.sp, color = Color.Gray
            )
            val ultimaAutAdmin = alertas.filter { it.estado == "AUTORIZADA" }.maxByOrNull { it.id }
            if (ultimaAutAdmin != null) {
                Card(
                    modifier = Modifier.fillMaxWidth(),
                    colors = CardDefaults.cardColors(containerColor = Color(0xFFE8F5E9))
                ) {
                    Column(modifier = Modifier.padding(12.dp)) {
                        Text("✓ Última alerta AUTORIZADA #${ultimaAutAdmin.id}", fontSize = 13.sp, fontWeight = FontWeight.SemiBold, color = Color(0xFF1B7A3D))
                        Text(
                            ultimaAutAdmin.medida + if (ultimaAutAdmin.horaMedida.isNotEmpty() && !ultimaAutAdmin.medida.contains(ultimaAutAdmin.horaMedida)) " desde las ${ultimaAutAdmin.horaMedida}" else "",
                            fontSize = 12.sp
                        )
                    }
                }
            }
            // Sugerencia del semáforo de hoy
            val sugerido = if (global == "ROJA") "ROJA" else if (global == "AMARILLA") "AMARILLA" else "AMARILLA"
            Card(modifier = Modifier.fillMaxWidth()) {
                Column(
                    modifier = Modifier.fillMaxWidth().background(colorNivel(sugerido)).padding(14.dp),
                    verticalArrangement = Arrangement.spacedBy(4.dp)
                ) {
                    Text("Semáforo de hoy sugiere: $sugerido", color = Color.White, fontSize = 14.sp, fontWeight = FontWeight.SemiBold)
                    Text("Elige el color de la alerta (ROJA requiere evidencia de peso ALTO o SENAPRED Roja).", color = Color.White, fontSize = 12.sp)
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.fillMaxWidth()) {
                        Button(
                            onClick = { colorAlerta = "AMARILLA" },
                            modifier = Modifier.weight(1f),
                            colors = ButtonDefaults.buttonColors(
                                containerColor = Color.White,
                                contentColor = Color(0xFF8D6E00)
                            )
                        ) { Text(if (colorAlerta == "AMARILLA") "✓ AMARILLA" else "AMARILLA", fontSize = 13.sp, fontWeight = FontWeight.Bold) }
                        Button(
                            onClick = { colorAlerta = "ROJA" },
                            modifier = Modifier.weight(1f),
                            colors = ButtonDefaults.buttonColors(
                                containerColor = Color.White,
                                contentColor = Color(0xFFC62828)
                            )
                        ) { Text(if (colorAlerta == "ROJA") "✓ ROJA" else "ROJA", fontSize = 13.sp, fontWeight = FontWeight.Bold) }
                    }
                }
            }
            Card(modifier = Modifier.fillMaxWidth()) {
                Column(
                    modifier = Modifier.fillMaxWidth().background(Color(0xFFEEF3FA)).padding(14.dp),
                    verticalArrangement = Arrangement.spacedBy(4.dp)
                ) {
                    Text("¿Cómo envío la primera alerta?", fontSize = 15.sp, fontWeight = FontWeight.SemiBold)
                    Text("1. Revisa la pestaña Reportes (fotos ya verificadas).", fontSize = 13.sp)
                    Text("2. Elige color y evidencia con peso. Escribe título y motivo.", fontSize = 13.sp)
                    Text("3. Marca la revisión obligatoria y toca “Elevar alerta (Botón 1)”.", fontSize = 13.sp)
                }
            }
            OutlinedTextField(value = tituloAlerta, onValueChange = { tituloAlerta = it },
                label = { Text("Título de la alerta") }, modifier = Modifier.fillMaxWidth())
            OutlinedTextField(value = mensajeAlerta, onValueChange = { mensajeAlerta = it },
                label = { Text("Mensaje / motivo de la alerta") }, modifier = Modifier.fillMaxWidth())
            Card(modifier = Modifier.fillMaxWidth()) {
                Column(modifier = Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                    Text("Revisión obligatoria antes de elevar:", fontSize = 14.sp, fontWeight = FontWeight.SemiBold)
                    Row(verticalAlignment = androidx.compose.ui.Alignment.CenterVertically) {
                        Checkbox(checked = revSemaforo, onCheckedChange = { revSemaforo = it })
                        Text("Revisé el semáforo (pestaña Semáforo)", fontSize = 13.sp)
                    }
                    Row(verticalAlignment = androidx.compose.ui.Alignment.CenterVertically) {
                        Checkbox(checked = revReportes, onCheckedChange = { revReportes = it })
                        Text("Revisé los reportes con foto (pestaña Reportes)", fontSize = 13.sp)
                    }
                    Row(verticalAlignment = androidx.compose.ui.Alignment.CenterVertically) {
                        Checkbox(checked = revOficiales, onCheckedChange = { revOficiales = it })
                        Text("Revisé las alertas oficiales (SENAPRED/GDACS)", fontSize = 13.sp)
                    }
                }
            }
            Text("Reporte que origina esta alerta (elige uno — peso ALTO primero):", fontSize = 14.sp)
            val evidencia = (reportes + historial).distinctBy { it.id }.sortedWith(
                compareByDescending<Reporte> { r ->
                    when {
                        r.estado == "VERIFICADO_COMUNIDAD" && r.votos >= 5 -> 3
                        r.ia == "APROBADA" -> 2
                        else -> 1
                    }
                }.thenByDescending { it.id }
            ).take(10)
            for (r in evidencia) {
                val sel = reporteSelId == r.id
                val peso = when {
                    r.estado == "VERIFICADO_COMUNIDAD" && r.votos >= 5 -> "PESO ALTO"
                    r.ia == "APROBADA" -> "PESO MEDIO"
                    else -> "PESO BAJO"
                }
                Column(modifier = Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                    Button(
                        onClick = { reporteSelId = r.id },
                        modifier = Modifier.fillMaxWidth(),
                        colors = ButtonDefaults.buttonColors(
                            containerColor = if (sel) Color(0xFF2F6FBE) else Color(0xFFEEF3FA),
                            contentColor = if (sel) Color.White else Color(0xFF1C1B1F)
                        )
                    ) { Text("#${r.id} · ${r.categoria}", fontSize = 12.sp, fontWeight = FontWeight.SemiBold, maxLines = 1) }
                    Text("$peso · ${r.autor} · IA ${r.ia} · votos ${r.votos}", fontSize = 11.sp, color = Color.Gray, maxLines = 1)
                }
            }
            val pesoSeleccionado = evidencia.firstOrNull { it.id == reporteSelId }?.let { r ->
                when {
                    r.estado == "VERIFICADO_COMUNIDAD" && r.votos >= 5 -> "ALTO"
                    r.ia == "APROBADA" -> "MEDIO"
                    else -> "BAJO"
                }
            } ?: "BAJO"
            val rojaSinPesoAlto = colorAlerta == "ROJA" && pesoSeleccionado != "ALTO"
            Button(
                enabled = revSemaforo && revReportes && revOficiales &&
                    tituloAlerta.isNotBlank() && mensajeAlerta.isNotBlank() && reporteSelId != null && !rojaSinPesoAlto,
                onClick = {
                    alcance.launch {
                        try {
                            withContext(Dispatchers.IO) {
                                val detalle = JSONObject()
                                    .put("reporte_origen_id", reporteSelId ?: 0)
                                    .put("color_sugerido", colorAlerta)
                                    .put("peso_evidencia", pesoSeleccionado)
                                    .put(
                                        "checklist", JSONObject()
                                            .put("semaforo", revSemaforo)
                                            .put("reportes", revReportes)
                                            .put("oficiales", revOficiales)
                                            .put("motivo", mensajeAlerta.isNotBlank())
                                    )
                                val cuerpo = JSONObject()
                                    .put("titulo", tituloAlerta)
                                    .put("mensaje", mensajeAlerta)
                                    .put("detalle", detalle)
                                    .toString()
                                peticion("/api/alertas", cuerpo, u.token)
                            }
                            aviso = "Alerta elevada ($colorAlerta, evidencia $pesoSeleccionado). Esperando autorización del Vicerrector."
                            pushSimTitulo = "Solicitud enviada al Vicerrector"
                            pushSimTexto = "Alerta elevada ($colorAlerta, evidencia $pesoSeleccionado). Esperando autorización. [Emulación local]"
                            notificar(contexto, pushSimTitulo!!, pushSimTexto!!, 1004)
                            tituloAlerta = ""
                            mensajeAlerta = ""
                            revSemaforo = false; revReportes = false; revOficiales = false; reporteSelId = null
                            cargarTodo()
                        } catch (e: Exception) { error = "No se pudo elevar: ${e.message}" }
                    }
                },
                modifier = Modifier.fillMaxWidth()
            ) { Text("Elevar alerta (Botón 1)") }
            Text("Para habilitar el botón: marca las 3 revisiones, escribe título y motivo, y elige el reporte de origen.", fontSize = 11.sp, color = Color.Gray)
            if (rojaSinPesoAlto) {
                Text("ROJA requiere evidencia de peso ALTO (reporte verificado con ≥5 votos). Elige otro reporte o usa AMARILLA.", fontSize = 12.sp, color = Color(0xFFC62828))
            }

            Text("SENAPRED manual (Operaciones):", fontSize = 14.sp)
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                for (nivel in listOf("AMARILLA", "ROJA", "NINGUNA")) {
                    OutlinedButton(
                        colors = ButtonDefaults.outlinedButtonColors(
                            containerColor = Color(0xFFEEF3FA), contentColor = Color(0xFF1C1B1F)
                        ),
                        onClick = {
                            alcance.launch {
                                try {
                                    withContext(Dispatchers.IO) {
                                        peticion("/api/oficiales/senapred",
                                            JSONObject().put("nivel", nivel).toString(), u.token)
                                    }
                                    aviso = "SENAPRED manual registrado: $nivel."
                                } catch (e: Exception) { error = "No se pudo registrar: ${e.message}" }
                            }
                        }
                    ) { Text(nivel, fontSize = 12.sp) }
                }
            }
        }

        // ---------- Panel Vicerrector: Botón 2 ----------
        if (u.rol == "VICERRECTOR" && pestana == 2) {
            Text("Solicitudes para autorizar (Botón 2)", fontSize = 20.sp)
            Text(
                "El Vicerrector escribe la medida final y la hora. La alerta vale solo por hoy; mañana se eleva una nueva si corresponde.",
                fontSize = 13.sp, color = Color.Gray
            )
            val nPendVice = alertas.count { it.estado == "PENDIENTE_VICERRECTOR" }
            if (nPendVice > 0) {
                Card(
                    modifier = Modifier.fillMaxWidth(),
                    colors = CardDefaults.cardColors(containerColor = Color(0xFFFFF8E1))
                ) {
                    Text("🔔 Tienes $nPendVice solicitud(es) pendiente(s) de autorización.", modifier = Modifier.padding(12.dp), fontSize = 13.sp, fontWeight = FontWeight.SemiBold, color = Color(0xFF8D6E00))
                }
            } else {
                Text("Sin solicitudes pendientes por ahora.", fontSize = 12.sp, color = Color.Gray)
            }
        }
        if ((u.rol == "ADMIN_SEDE" || u.rol == "VICERRECTOR") && pestana == 2) {
            OutlinedButton(onClick = {
                pushSimTitulo = "🚨 ALERTA SEDE · EMULACIÓN (ejemplo)"
                pushSimTexto = "Clases presenciales suspendidas desde las 17:00. [Demostración: esto NO es una alerta real ni un envío masivo.]"
                notificar(contexto, pushSimTitulo!!, pushSimTexto!!, 1009)
            }, modifier = Modifier.fillMaxWidth()) { Text("📲 Probar emulación de notificación (ejemplo)") }
        }
        if ((u.rol == "ADMIN_SEDE" || u.rol == "VICERRECTOR") && pestana == 2) {
            for (a in alertas.sortedWith(compareBy<Solicitud> { it.estado != "PENDIENTE_VICERRECTOR" }.thenByDescending { it.id })) {
                Card(modifier = Modifier.fillMaxWidth()) {
                    Column(modifier = Modifier.padding(14.dp)) {
                        Text("#${a.id} · ${a.titulo}", fontSize = 15.sp)
                        Text("Estado: ${a.estado} · Creada por: ${a.creadoPor}", fontSize = 12.sp, color = Color.Gray)
                        if (a.detalleResumen.isNotEmpty()) {
                            Text(a.detalleResumen, fontSize = 12.sp, color = Color(0xFF2F6FBE))
                        }
                        if (a.colorSugerido.isNotEmpty()) {
                            Text("Color enviado por Admin: ${a.colorSugerido} · Peso evidencia: ${a.pesoEvidencia.ifEmpty { "—" }}", fontSize = 13.sp, fontWeight = FontWeight.SemiBold, color = colorNivel(a.colorSugerido))
                        }
                        if (a.reporteOrigenId > 0) {
                            val repOrigen = (reportes + historial).distinctBy { it.id }.firstOrNull { it.id == a.reporteOrigenId }
                            if (repOrigen != null) {
                                Text("Foto/evidencia de origen #${repOrigen.id}: ${repOrigen.categoria} · ${repOrigen.zona} · ${repOrigen.autor} · IA ${repOrigen.ia} · votos ${repOrigen.votos}", fontSize = 12.sp, color = Color.Gray)
                                FotoReporte(repOrigen.id)
                            }
                        }
                        if (a.medida.isNotEmpty()) {
                            // Evita duplicar la hora si la medida ya la trae escrita.
                            val anexar = a.horaMedida.isNotEmpty() && !a.medida.contains(a.horaMedida)
                            Text("Medida autorizada: ${a.medida}" + if (anexar) " desde las ${a.horaMedida}" else "", fontSize = 13.sp, color = Color(0xFF1B7A3D))
                        }
                        if (u.rol == "VICERRECTOR" && a.estado == "PENDIENTE_VICERRECTOR") {
                            Column(modifier = Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                                Card(modifier = Modifier.fillMaxWidth(), colors = CardDefaults.cardColors(containerColor = Color(0xFFFFF8E1))) {
                                    Column(modifier = Modifier.padding(12.dp)) {
                                        Text("Tu revisión antes de autorizar (segundo par de ojos):", fontSize = 14.sp, fontWeight = FontWeight.SemiBold)
                                        Row(verticalAlignment = androidx.compose.ui.Alignment.CenterVertically) {
                                            Checkbox(checked = revVicePilar, onCheckedChange = { revVicePilar = it })
                                            Text("Revisé el pilar y el color enviado por el Admin", fontSize = 13.sp)
                                        }
                                        Row(verticalAlignment = androidx.compose.ui.Alignment.CenterVertically) {
                                            Checkbox(checked = revViceFoto, onCheckedChange = { revViceFoto = it })
                                            Text("Revisé la foto del reporte de origen", fontSize = 13.sp)
                                        }
                                        Row(verticalAlignment = androidx.compose.ui.Alignment.CenterVertically) {
                                            Checkbox(checked = revViceOficiales, onCheckedChange = { revViceOficiales = it })
                                            Text("Revisé oficiales y motivo del Admin", fontSize = 13.sp)
                                        }
                                    }
                                }
                                OutlinedTextField(
                                    value = medidaAlerta, onValueChange = { medidaAlerta = it },
                                    label = { Text("Medida final (ej: Clases presenciales suspendidas desde las 17:00)") },
                                    modifier = Modifier.fillMaxWidth()
                                )
                                OutlinedTextField(
                                    value = horaAlerta, onValueChange = { horaAlerta = it },
                                    label = { Text("Hora de inicio de la medida (ej: 17:00)") },
                                    modifier = Modifier.fillMaxWidth()
                                )
                                fun ejecutarAutorizacion() {
                                    alcance.launch {
                                        try {
                                            withContext(Dispatchers.IO) {
                                                peticion("/api/alertas/${a.id}/autorizar",
                                                    JSONObject()
                                                        .put("aprobar", true)
                                                        .put("medida", medidaAlerta)
                                                        .put("hora_medida", horaAlerta)
                                                        .toString(), u.token)
                                            }
                                            val textoAutorizada = "Alerta #${a.id} AUTORIZADA — ${medidaAlerta}" + if (!medidaAlerta.contains(horaAlerta)) " desde las $horaAlerta." else "."
                                            aviso = textoAutorizada
                                            pushSimTitulo = "🚨 ALERTA SEDE · AUTORIZADA"
                                            pushSimTexto = "$textoAutorizada [Emulación local: el push masivo FCM a la comunidad es la etapa siguiente.]"
                                            notificar(contexto, pushSimTitulo!!, pushSimTexto!!, 1003)
                                            medidaAlerta = ""; horaAlerta = ""
                                            revVicePilar = false; revViceFoto = false; revViceOficiales = false
                                            cargarTodo()
                                        } catch (e: Exception) { error = "No se pudo autorizar: ${e.message}" }
                                    }
                                }
                                Column(modifier = Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                                    Button(
                                        modifier = Modifier.fillMaxWidth().height(54.dp),
                                        enabled = medidaAlerta.isNotBlank() && horaAlerta.isNotBlank() && revVicePilar && revViceFoto && revViceOficiales,
                                        onClick = {
                                            val act = contexto as? Activity
                                            if (act == null) {
                                                error = "No se pudo autorizar: biometría no disponible en este equipo."
                                            } else {
                                                val executor = ContextCompat.getMainExecutor(act)
                                                if (Build.VERSION.SDK_INT >= 28) {
                                                    val builder = android.hardware.biometrics.BiometricPrompt.Builder(act)
                                                        .setTitle("Autorizar alerta (Botón 2)")
                                                        .setSubtitle("Confirma con tu huella, rostro o el PIN del equipo")
                                                        .setConfirmationRequired(false)
                                                    if (Build.VERSION.SDK_INT >= 30) {
                                                        // Con credencial del equipo NO se puede mostrar botón negativo (Android lo rechaza).
                                                        builder.setAllowedAuthenticators(
                                                            android.hardware.biometrics.BiometricManager.Authenticators.BIOMETRIC_WEAK or
                                                                android.hardware.biometrics.BiometricManager.Authenticators.DEVICE_CREDENTIAL
                                                        )
                                                    } else {
                                                        builder.setNegativeButton("Cancelar", executor) { _, _ -> error = "Autorización cancelada." }
                                                    }
                                                    val prompt = builder.build()
                                                    prompt.authenticate(
                                                        android.os.CancellationSignal(), executor,
                                                        object : android.hardware.biometrics.BiometricPrompt.AuthenticationCallback() {
                                                            override fun onAuthenticationSucceeded(result: android.hardware.biometrics.BiometricPrompt.AuthenticationResult?) {
                                                                ejecutarAutorizacion()
                                                            }
                                                            override fun onAuthenticationError(code: Int, msg: CharSequence?) {
                                                                error = "Autorización cancelada: $msg"
                                                            }
                                                            override fun onAuthenticationFailed() {
                                                                // Intento no reconocido: el prompt sigue abierto.
                                                            }
                                                        }
                                                    )
                                                } else {
                                                    error = "La biometría requiere Android 9 o superior en este equipo."
                                                }
                                            }
                                        }
                                    ) { Text("🔔 Autorizar con huella y avisar (Botón 2)", fontSize = 13.sp, fontWeight = FontWeight.Bold, textAlign = TextAlign.Center, modifier = Modifier.fillMaxWidth()) }
                                    OutlinedButton(
                                        modifier = Modifier.fillMaxWidth().height(48.dp),
                                        colors = ButtonDefaults.outlinedButtonColors(
                                            containerColor = Color(0xFFFDECEC), contentColor = Color(0xFF8E1616)
                                        ),
                                        onClick = {
                                            alcance.launch {
                                                try {
                                                    withContext(Dispatchers.IO) {
                                                        peticion("/api/alertas/${a.id}/autorizar",
                                                            JSONObject().put("aprobar", false).toString(), u.token)
                                                    }
                                                    aviso = "Alerta #${a.id} RECHAZADA."
                                                    revVicePilar = false; revViceFoto = false; revViceOficiales = false
                                                    cargarTodo()
                                                } catch (e: Exception) { error = "No se pudo rechazar: ${e.message}" }
                                            }
                                        }
                                    ) { Text("Rechazar solicitud", fontSize = 13.sp, fontWeight = FontWeight.SemiBold, textAlign = TextAlign.Center, modifier = Modifier.fillMaxWidth()) }
                                    Text("Primero marca tu revisión (pilar, foto y oficiales). Al autorizar: se pide tu huella/PIN, queda el sello SHA-256 y se avisa de inmediato en la app del Admin. El envío masivo FCM a toda la comunidad es etapa siguiente.", fontSize = 11.sp, color = Color.Gray)
                                }
                            }
                        }
                    }
                }
            }
        }
    } // fin columna interior
    } // fin columna exterior
}

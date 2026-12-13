package cl.inacap.alertasede

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import cl.inacap.alertasede.ui.theme.AlertaSedeTheme
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL

// La app NO calcula reglas: solo muestra lo que el servidor ya evaluó.
// En el emulador se usa 127.0.0.1 + `adb reverse tcp:8091` (Mac -> túnel SSH -> VPS).
private const val API_URL = "http://127.0.0.1:8091/api/semaforo"

data class Pilar(val nombre: String, val nivel: String, val motivo: String, val hora: String)

fun colorNivel(nivel: String): Color = when (nivel) {
    "VERDE" -> Color(0xFF1B7A3D)
    "AMARILLA" -> Color(0xFFE6A817)
    "ROJA" -> Color(0xFFC62828)
    else -> Color(0xFF78909C) // SIN_DATOS
}

suspend fun cargarSemaforo(): Pair<String, List<Pilar>> = withContext(Dispatchers.IO) {
    val conexion = URL(API_URL).openConnection() as HttpURLConnection
    conexion.connectTimeout = 8000
    conexion.readTimeout = 12000
    val texto = conexion.inputStream.bufferedReader().use { it.readText() }
    conexion.disconnect()
    val raiz = JSONObject(texto)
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
            pilares.add(
                Pilar(
                    nombre = nombre,
                    nivel = p.optString("nivel", "SIN_DATOS"),
                    motivo = p.optString("motivo", "Sin información"),
                    hora = p.optString("evaluated_at", "")
                )
            )
        }
    }
    raiz.optString("nivel_global", "SIN_DATOS") to pilares
}

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            AlertaSedeTheme {
                Scaffold(modifier = Modifier.fillMaxSize()) { innerPadding ->
                    PantallaSemaforo(modifier = Modifier.padding(innerPadding))
                }
            }
        }
    }
}

@Composable
fun PantallaSemaforo(modifier: Modifier = Modifier) {
    var global by remember { mutableStateOf("CARGANDO") }
    var pilares by remember { mutableStateOf<List<Pilar>>(emptyList()) }
    var error by remember { mutableStateOf<String?>(null) }
    val alcance = rememberCoroutineScope()

    fun cargar() {
        alcance.launch {
            error = null
            try {
                val (g, lista) = cargarSemaforo()
                global = g
                pilares = lista
            } catch (e: Exception) {
                error = "Sin conexión con la API: ${e.message}"
            }
        }
    }

    LaunchedEffect(Unit) { cargar() }

    Column(
        modifier = modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        Text("Alerta Sede · Maipú", fontSize = 26.sp, style = MaterialTheme.typography.headlineMedium)
        Text("Semáforo en vivo desde el servidor", fontSize = 14.sp, color = Color.Gray)

        Card(modifier = Modifier.fillMaxWidth()) {
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .background(colorNivel(global))
                    .padding(18.dp)
            ) {
                Text("NIVEL GLOBAL", color = Color.White, fontSize = 13.sp)
                Text(global, color = Color.White, fontSize = 34.sp)
            }
        }

        Button(onClick = { cargar() }, modifier = Modifier.fillMaxWidth()) {
            Text("Actualizar")
        }

        if (error != null) {
            Text(error!!, color = Color(0xFFC62828))
            Text("Revisa que el túnel SSH (puerto 8091) esté activo en el Mac.", fontSize = 13.sp)
        }

        for (pilar in pilares) {
            Card(modifier = Modifier.fillMaxWidth()) {
                Column(modifier = Modifier.padding(14.dp)) {
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.SpaceBetween
                    ) {
                        Text(pilar.nombre, fontSize = 17.sp)
                        Text(
                            pilar.nivel,
                            color = Color.White,
                            modifier = Modifier
                                .background(colorNivel(pilar.nivel), RoundedCornerShape(8.dp))
                                .padding(horizontal = 10.dp, vertical = 3.dp)
                        )
                    }
                    Text(pilar.motivo, fontSize = 14.sp, modifier = Modifier.padding(top = 6.dp))
                    if (pilar.hora.isNotEmpty()) {
                        Text(pilar.hora, fontSize = 11.sp, color = Color.Gray)
                    }
                }
            }
        }
    }
}

package cl.inacap.alertasede.ui.theme

import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Shapes
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp

// Esquema claro FIJO (sin colores dinamicos del fondo de pantalla):
// los colores dinamicos dejaban botones blancos con texto blanco en algunos equipos.
private val AlertaSedeColors = lightColorScheme(
    primary = Color(0xFF2F6FBE),
    onPrimary = Color.White,
    secondary = Color(0xFF5B8DC9),
    onSecondary = Color.White,
    tertiary = Color(0xFFC2185B),
    onTertiary = Color.White,
    background = Color(0xFFF7F7F7),
    onBackground = Color(0xFF1C1B1F),
    surface = Color.White,
    onSurface = Color(0xFF1C1B1F),
    surfaceVariant = Color(0xFFF4F4F4),
    onSurfaceVariant = Color(0xFF44474F),
    outline = Color(0xFFC4C7CF),
    // QA diseño/UX: contenedores de tarjetas NEUTROS. Sin esto, Material3
    // usa su paleta lila por defecto y cada tarjeta se ve morada, distinta
    // de las tarjetas blancas del inicio del alumno.
    surfaceContainerLowest = Color.White,
    surfaceContainerLow = Color.White,
    surfaceContainer = Color(0xFFF4F4F4),
    surfaceContainerHigh = Color(0xFFEEF3FA),
    surfaceContainerHighest = Color(0xFFE3EEF9)
)

@Composable
fun AlertaSedeTheme(content: @Composable () -> Unit) {
    // QA diseño: esquinas más redondeadas en tarjetas/campos (menos cuadrado).
    val formas = Shapes(
        extraSmall = RoundedCornerShape(10.dp),
        small = RoundedCornerShape(14.dp),
        medium = RoundedCornerShape(18.dp),
        large = RoundedCornerShape(22.dp),
        extraLarge = RoundedCornerShape(28.dp)
    )
    MaterialTheme(
        colorScheme = AlertaSedeColors,
        typography = Typography,
        shapes = formas,
        content = content
    )
}

---
name: "APP INACAP · Alerta Sede"
description: "Sistema de diseño oficial móvil para APP INACAP (Sede Maipú, Chile) y el módulo de alertas institucionales Alerta Sede."
---

## Overview

Sistema de diseño móvil nativo para **APP INACAP** y su módulo de emergencia perimetral **Alerta Sede** (INACAP Sede Maipú, Chile). Combina la claridad institucional de la aplicación académica con jerarquías de alerta de alta visibilidad para estudiantes, docentes y dirección de sede. El estilo es **Corporativo / Moderno** en modo claro exclusivo: barra superior negra sólida (`#000000`), lienzo gris frío (`#F7F9FB`), tarjetas blancas (`#FFFFFF`) con esquinas suaves de `16px` y acentos precisos en Azul INACAP (`#1B6CA8`) y Rojo Alerta (`#D91E2A`).

## Colors

La paleta respeta exactamente la interfaz de referencia de APP INACAP e incorpora roles semánticos de emergencia y gobernanza con contraste WCAG AA verificado.

- **Top Bar:** Barra superior institucional negra (`#000000`) con iconografía y título en blanco puro (`#FFFFFF`).
- **Primary (Azul INACAP):** `#1B6CA8` para pestañas segmentadas activas, navegación inferior activa y contadores de correo.
- **Alert (Rojo Alerta & Rosa Institucional):** `#D91E2A` para alertas críticas, semáforo rojo y botón ejecutivo de autorización; `#D85B83` para el borde e insignia de aviso superior.
- **Soft Surfaces:** `#EEF3F7` (Ice Blue) para tarjetas de notas y sesiones activas, y `#F4D5E3` (Pastel Rose) para bloques destacados de horario.

```yaml
colors:
  top-bar: "#000000"
  on-top-bar: "#FFFFFF"
  primary: "#1B6CA8"
  on-primary: "#FFFFFF"
  primary-soft: "#EEF3F7"
  on-primary-soft: "#111827"
  primary-bar: "#4A89BC"
  alert: "#D91E2A"
  on-alert: "#FFFFFF"
  alert-rose: "#D85B83"
  on-alert-rose: "#1F1F1F"
  alert-soft: "#FDE8E8"
  on-alert-soft: "#930013"
  highlight-rose: "#F4D5E3"
  on-highlight-rose: "#111827"
  rose-accent: "#9E1D4B"
  success: "#15803D"
  on-success: "#FFFFFF"
  success-soft: "#DCFCE7"
  on-success-soft: "#14532D"
  warning: "#B45309"
  on-warning: "#FFFFFF"
  warning-soft: "#FEF3C7"
  on-warning-soft: "#78350F"
  surface-app: "#F7F9FB"
  surface: "#FFFFFF"
  on-surface: "#111827"
  on-surface-muted: "#6B7280"
  outline: "#E5E7EB"
  outline-strong: "#D1D5DB"
  tile-mail: "#E8ECFD"
  on-tile-mail: "#4338CA"
  tile-trayectoria: "#FFF0E5"
  on-tile-trayectoria: "#C2410C"
  tile-ambiente: "#FCE8F0"
  on-tile-ambiente: "#BE185D"
  tile-estudia: "#FAF7E8"
  tile-estudia-circle: "#FFF5CC"
  on-tile-estudia: "#B45309"
  tile-horario: "#E6F2FA"
  on-tile-horario: "#1B6CA8"
  tile-credencial: "#FCE8EE"
  on-tile-credencial: "#D31D29"
```

## Typography

Tipografía limpia sans-serif (**Inter**, equivalente web de Roboto / SF Pro) para toda la interfaz académica y operativa, acompañada de **JetBrains Mono** para sellos criptográficos SHA-256 y marcas técnicas de auditoría.

```yaml
typography:
  headline-lg:
    fontFamily: "Inter"
    fontSize: 20px
    fontWeight: 700
    lineHeight: 26px
    letterSpacing: -0.2px
  headline-md:
    fontFamily: "Inter"
    fontSize: 18px
    fontWeight: 700
    lineHeight: 24px
    letterSpacing: -0.1px
  title-lg:
    fontFamily: "Inter"
    fontSize: 16px
    fontWeight: 700
    lineHeight: 22px
    letterSpacing: 0px
  title-md:
    fontFamily: "Inter"
    fontSize: 15px
    fontWeight: 600
    lineHeight: 20px
    letterSpacing: 0px
  title-sm:
    fontFamily: "Inter"
    fontSize: 14px
    fontWeight: 600
    lineHeight: 18px
    letterSpacing: 0px
  body-md:
    fontFamily: "Inter"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 20px
    letterSpacing: 0px
  body-sm:
    fontFamily: "Inter"
    fontSize: 13px
    fontWeight: 400
    lineHeight: 18px
    letterSpacing: 0px
  label-lg:
    fontFamily: "Inter"
    fontSize: 14px
    fontWeight: 600
    lineHeight: 18px
    letterSpacing: 0px
  label-md:
    fontFamily: "Inter"
    fontSize: 12px
    fontWeight: 600
    lineHeight: 16px
    letterSpacing: 0px
  label-sm:
    fontFamily: "Inter"
    fontSize: 11px
    fontWeight: 600
    lineHeight: 14px
    letterSpacing: 0.1px
  mono-sm:
    fontFamily: "JetBrains Mono"
    fontSize: 11px
    fontWeight: 500
    lineHeight: 16px
    letterSpacing: 0px
```

## Layout & Spacing

Diseño móvil fluido (`390px` de ancho base) con márgenes laterales constantes de `16px`, barra superior fija de `56px` y barra de navegación inferior fija de `68px` con 5 destinos. Escala espacial estricta de `4px`.

```yaml
spacing:
  gutter-xs: 4px
  gutter-sm: 8px
  gutter-md: 12px
  gutter-lg: 16px
  gutter-xl: 24px
  page-margin: 16px
```

## Elevation & Depth

Las tarjetas principales utilizan fondo blanco puro (`#FFFFFF`) con sombra ambiental sutil (`shadow-sm`) sobre el fondo `#F7F9FB`. No se utilizan efectos de desenfoque (`backdrop-blur`) ni gradientes decorativos. Las tarjetas de alerta crítica añaden un borde definido de `1.5px` en `#D91E2A` o `#D85B83` para separación inmediata.

## Shapes

Esquinas redondeadas suaves de `16px` (`rounded-lg`) en todas las tarjetas principales, `12px` (`rounded-md`) en tarjetas internas e ítems de feed, y `9999px` (`rounded-full`) en pestañas segmentadas, insignias y botones de icono circular.

```yaml
rounded:
  sm: 6px
  DEFAULT: 12px
  md: 12px
  lg: 16px
  xl: 20px
  full: 9999px
```

## Motion & Micro-interaction

Transiciones rápidas y sobrias enfocadas en retroalimentación táctil inmediata sin animaciones decorativas continuas.

```yaml
motion:
  state-change:
    duration: 120ms
    delay: 0ms
    timingFunction: ease-out
  surface-enter:
    duration: 220ms
    delay: 0ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
  surface-exit:
    duration: 150ms
    delay: 0ms
    timingFunction: cubic-bezier(0.3, 0, 1, 1)
```

## Voice & Content Strategy

Español de Chile, institucional, directo y verificable. Títulos en mayúsculas solo para la barra superior (`APP INACAP`) y estados críticos de alerta (`ALERTA ROJA`, `SEMÁFORO ROJO`). Fechas en formato chileno (`Lunes 23 nov.`, `07:41 hrs`), decimales con coma (`6,4 mm/h`, `1,5 km`) y miles con punto (`4.302 usuarios`, `4.120 alumnos`).

## Components

Component implementations live as individual HTML sticker sheet files in
`components/`. Each file contains the canonical, styled HTML components with
`<!-- COMPONENT: name -->` comment markers. Read each file before use.

- **Badge** → `@components/badge.html`: `badge-numeric`, `badge-dot`
- **Button** → `@components/button.html`: `button-primary`, `button-icon`, `button-with-icon`
- **Card** → `@components/card.html`: `card-elevated`, `card-action`, `card-interactive`, `card-interactive-2`
- **Tabs** → `@components/tabs.html`: `tabs-horizontal`, `tabs-with-icon`

# Jira Workflow Automation

Script en Python para automatizar transiciones de **Test Cases** (u otros tipos configurados) en Jira mediante la API REST.

El script valida las incidencias, confirma la ejecución con el usuario, ejecuta todas las transiciones disponibles hasta el último estado del workflow, agrega un comentario y genera archivos de auditoría.

---

## Características

- Validación de existencia de la incidencia.
- Validación del tipo de Issue.
- Confirmación antes de ejecutar cambios.
- Ejecución automática del workflow completo.
- Agrega comentario al finalizar.
- Genera un snapshot de las transiciones disponibles (`transitions.json`).
- Genera un log de errores (`error_log.txt`) en caso de fallos.
- Soporta múltiples incidencias al mismo tiempo.

---

## Requisitos

- Python 3.10 o superior
- Acceso a Jira Cloud
- API Token de Atlassian

Instalar dependencias:

```bash
pip install requests
```

---

## Estructura del proyecto

```
Jira_Script/
│
├── main.py
├── jira_client.py
├── utils.py
├── config.example.py
├── .gitignore
│
├── transitions.json        # Se genera automáticamente
├── error_log.txt           # Se genera únicamente si existen errores
│
└── README.md
```

---

## Configuración

Crear un archivo llamado:

```
config.py
```

Tomando como base el archivo:

```
config.example.py
```

Completar los datos correspondientes:

```python
JIRA_URL = "https://empresa.atlassian.net"
JIRA_EMAIL = "correo@empresa.com"
JIRA_TOKEN = "TOKEN"
```

> **Importante**
>
> `config.py` contiene credenciales y **no debe subirse al repositorio**.

---

## Tipos de incidencia permitidos

Actualmente el script acepta los siguientes tipos:

- Test Case
- Test
- test-case
- test case
- test plan
- Test-Plan
- Test execution
- Test Set

Pueden modificarse desde la variable:

```python
VALID_ISSUE_TYPES
```

---

## Workflow

El flujo de estados se encuentra definido en:

```python
WORKFLOW
```

Por defecto:

```
Pendiente
↓
En Creacion
↓
EN REVISI0N
↓
aprobado
↓
Pendiente ejecucion
↓
BLOQUEAD0
↓
EN PAUSA
↓
En ejecucion
↓
Done
```

El script identifica el estado actual y únicamente ejecuta las transiciones restantes hasta llegar al último estado.

---

## Ejecución

Ejecutar:

```bash
python main.py
```

El programa solicitará los VSFT:

```
Ingrese los VSFT separados por coma:
```

Ejemplo:

```
VSFT-1001, VSFT-1002, VSFT-1003
```

También acepta:

```
1001,1002,1003
```

El prefijo `VSFT-` será agregado automáticamente cuando sea necesario.

---

## Flujo de ejecución

1. Solicita las incidencias.
2. Consulta Jira.
3. Valida que existan.
4. Valida el tipo de Issue.
5. Muestra un resumen.
6. Solicita confirmación.
7. Ejecuta todas las transiciones posibles.
8. Agrega un comentario.
9. Genera `transitions.json`.
10. Genera `error_log.txt` únicamente si ocurre algún error.

---

## Archivos generados

### transitions.json

Contiene la respuesta de Jira con las transiciones disponibles de una de las incidencias procesadas.

Puede utilizarse para depuración o análisis del workflow.

---

### error_log.txt

Se genera únicamente cuando ocurre algún error.

Ejemplo:

```
VSFT-1001 | No existe transición para: EN PAUSA

VSFT-1020 | Error comentario | 403 Forbidden

VSFT-1035 | Tipo inválido: Story
```

---

## Ejemplo de salida

```
==========================================
VALIDACIÓN DE INCIDENCIAS
==========================================

✔ VSFT-1001 | Login exitoso | STATUS: Pendiente

✔ VSFT-1002 | Compra de producto | STATUS: En Creacion

==========================================
CONFIRMACIÓN GLOBAL
==========================================

¿Confirma ejecución para todas? S/N:
```

---

## Consideraciones

- El script únicamente ejecuta transiciones disponibles en Jira.
- Si una transición no existe para una incidencia, el proceso continúa con las siguientes.
- Los errores de una incidencia no detienen la ejecución del resto.
- Al finalizar siempre se intenta agregar un comentario indicando que el workflow fue ejecutado mediante el script.

---

## Seguridad

No subir al repositorio:

- `config.py`
- `.env`
- `error_log.txt`
- `transitions.json` (opcional)
- `__pycache__/`
- `.venv/`

Estas rutas ya deberían encontrarse incluidas en el archivo `.gitignore`.

---

## Autor

Desarrollado para automatizar la ejecución masiva de workflows en Jira mediante la API REST de Atlassian.
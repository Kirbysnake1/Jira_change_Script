from jira_client import JiraClient
import json

# ==========================================
# CLIENTE JIRA
# ==========================================

jira = JiraClient()

# ==========================================
# CONFIGURACIÓN
# ==========================================

VALID_ISSUE_TYPES = [
    "Test Case",
    "Test",
    "test-case",
    "test case",
    "test plan",
    "Test-Plan",
    "Test execution",
    "Test Set"
]

WORKFLOW = [
    "Pendiente",
    "En Creacion",
    "EN REVISI0N",
    "aprobado",
    "Pendiente ejecucion",
    "BLOQUEAD0",
    "EN PAUSA",
    "En ejecucion",
    "Done"
]

ERROR_LOG = []

# ==========================================
# PEDIR ISSUES AL USUARIO
# ==========================================

print("\n==========================================")
print("INGRESO DE TEST CASES")
print("==========================================\n")

input_issues = input(
    "Ingrese los VSFT separados por coma: "
).strip()

ISSUES = [
    issue.strip().upper()
    for issue in input_issues.split(",")
    if issue.strip()
]

ISSUES = [
    issue if issue.startswith("VSFT-") else f"VSFT-{issue}"
    for issue in ISSUES
]

if not ISSUES:
    print("\nNo se ingresaron incidencias.")
    exit()


# ==========================================
# VALIDAR ISSUES ANTES DE EJECUTAR
# ==========================================

valid_issues = []

print("\n==========================================")
print("VALIDACIÓN DE INCIDENCIAS")
print("==========================================\n")

for issue in ISSUES:

    try:
        issue_data = jira.get_issue(issue)

        issue_type = issue_data["fields"]["issuetype"]["name"]
        issue_summary = issue_data["fields"]["summary"]
        current_status = issue_data["fields"]["status"]["name"]

        if issue_type.lower() not in [
            x.lower()
            for x in VALID_ISSUE_TYPES
        ]:
            error_message = (
                f"{issue} | Tipo inválido: {issue_type}"
            )

            print(f"✖ {error_message}")
            ERROR_LOG.append(error_message)
            continue

        valid_issues.append({
            "key": issue,
            "summary": issue_summary,
            "status": current_status,
            "type": issue_type
        })

        print(f"✔ {issue} | {issue_summary} | STATUS: {current_status}")

    except Exception as error:

        error_message = (
            f"{issue} | Error consultando issue | {str(error)}"
        )

        print(f"✖ {error_message}")
        ERROR_LOG.append(error_message)


if not valid_issues:
    print("\nNo hay incidencias válidas para ejecutar.")
    exit()


# ==========================================
# CONFIRMACIÓN GLOBAL
# ==========================================

print("\n==========================================")
print("CONFIRMACIÓN GLOBAL")
print("==========================================\n")

print("Se ejecutará el workflow para las siguientes incidencias:\n")

for issue in valid_issues:
    print(
        f"{issue['key']} | "
        f"{issue['summary']} | "
        f"TYPE: {issue['type']} | "
        f"STATUS ACTUAL: {issue['status']}"
    )

confirmation = input(
    "\n¿Confirma ejecución para todas? S/N: "
).strip().lower()

if confirmation != "s":
    print("\nAutomatización cancelada por usuario.")
    exit()


# ==========================================
# FUNCIÓN WORKFLOW
# ==========================================

def execute_workflow(issue_key, current_status):

    issue_errors = []

    normalized_current_status = current_status.strip().lower()

    workflow_lower = [status.lower() for status in WORKFLOW]

    if normalized_current_status not in workflow_lower:

        error_message = (
            f"{issue_key} | Status actual no existe en workflow: {current_status}"
        )

        print(f"✖ {error_message}")
        issue_errors.append(error_message)
        return issue_errors

    current_index = workflow_lower.index(normalized_current_status)
    remaining_workflow = WORKFLOW[current_index + 1:]

    if not remaining_workflow:
        print(f"\n✔ {issue_key} ya está en el último estado del workflow.")
        return issue_errors

    for target_status in remaining_workflow:

        try:
            current_transitions = jira.get_transitions(issue_key)
            available_transitions = current_transitions["transitions"]

            matching_transition = None

            for transition in available_transitions:
                if transition["to"]["name"].strip().lower() == target_status.strip().lower():
                    matching_transition = transition
                    break

            if not matching_transition:

                error_message = (
                    f"{issue_key} | No existe transición para: {target_status}"
                )

                print(f"⚠ {error_message}")
                issue_errors.append(error_message)
                continue

            response = jira.transition_issue(
                issue_key=issue_key,
                transition_id=matching_transition["id"]
            )

            if response["status_code"] == 204:

                print(
                    f"✔ {issue_key} | Transición ejecutada "
                    f"| ID: {matching_transition['id']} "
                    f"| STATUS: {target_status}"
                )

            else:

                error_message = (
                    f"{issue_key} | Error transición "
                    f"| STATUS CODE: {response['status_code']} "
                    f"| RESPONSE: {response['response']}"
                )

                print(f"✖ {error_message}")
                issue_errors.append(error_message)

        except Exception as error:

            error_message = (
                f"{issue_key} | Exception transición | {str(error)}"
            )

            print(f"✖ {error_message}")
            issue_errors.append(error_message)

    return issue_errors


# ==========================================
# EJECUCIÓN GENERAL
# ==========================================

print("\n==========================================")
print("EJECUCIÓN EN CASCADA")
print("==========================================\n")

for issue in valid_issues:

    print("\n------------------------------------------")
    print(f"INICIANDO: {issue['key']}")
    print("------------------------------------------\n")

    issue_errors = execute_workflow(
        issue["key"],
        issue["status"]
    )

    ERROR_LOG.extend(issue_errors)

    try:

        comment_text = (
            "Workflow automatizado ejecutado (Script Ejecutado)."
            if issue_errors
            else "Workflow automatizado ejecutado correctamente."
        )

        jira.add_comment(issue["key"], comment_text)

        print(f"✔ {issue['key']} | Comentario agregado")

    except Exception as error:

        error_message = f"{issue['key']} | Error comentario | {str(error)}"
        print(f"✖ {error_message}")
        ERROR_LOG.append(error_message)


# ==========================================
# TRANSITIONS SNAPSHOT
# ==========================================

try:

    transitions = jira.get_transitions(valid_issues[0]["key"])

    with open("transitions.json", "w", encoding="utf-8") as file:
        json.dump(transitions, file, indent=4, ensure_ascii=False)

    print("\n✔ Archivo transitions.json generado")

except Exception as error:
    print(f"✖ Error transitions.json | {str(error)}")
    ERROR_LOG.append(str(error))


# ==========================================
# LOGS
# ==========================================

if ERROR_LOG:

    with open("error_log.txt", "w", encoding="utf-8") as file:
        for error in ERROR_LOG:
            file.write(error + "\n")

    print("\n⚠ Se generó error_log.txt")

else:
    print("\n✔ Flujo completado sin errores")


print("\n==========================================")
print("PROCESO FINALIZADO")
print("==========================================")
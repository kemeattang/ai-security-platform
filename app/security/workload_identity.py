STATIC_CREDENTIAL_NAMES = {
    "AWS_ACCESS_KEY_ID",
    "AWS_SECRET_ACCESS_KEY",
    "AWS_SESSION_TOKEN",
    "AZURE_CLIENT_SECRET",
    "GOOGLE_APPLICATION_CREDENTIALS",
}


def validate_workload_identity(
    pod_spec: dict,
) -> list[str]:

    violations = []

    account = pod_spec.get(
        "serviceAccountName"
    )

    if not isinstance(account, str) or (
        not account.strip()
        or account == "default"
    ):
        violations.append(
            "Dedicated service account required"
        )

    if pod_spec.get(
        "automountServiceAccountToken"
    ) is not False:
        violations.append(
            "Automatic token mounting must be disabled"
        )

    if pod_spec.get("hostNetwork"):
        violations.append(
            "Host networking is not allowed"
        )

    containers = (
        pod_spec.get("containers", [])
        + pod_spec.get("initContainers", [])
        + pod_spec.get("ephemeralContainers", [])
    )

    for container in containers:

        name = container.get("name", "unknown")

        for env in container.get("env", []):

            if env.get("name") in STATIC_CREDENTIAL_NAMES:
                violations.append(
                    f"{name}: prohibited credential variable"
                )

        if container.get("envFrom"):
            violations.append(
                f"{name}: bulk environment imports require review"
            )

        security = container.get(
            "securityContext", {}
        )

        if security.get("privileged"):
            violations.append(
                f"{name}: privileged execution prohibited"
            )

        if security.get(
            "allowPrivilegeEscalation"
        ) is not False:
            violations.append(
                f"{name}: privilege escalation must be disabled"
            )

    return violations

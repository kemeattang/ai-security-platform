from app.security.workload_identity import (
    validate_workload_identity,
)


def secure_spec():
    return {
        "serviceAccountName": "embedding-worker",
        "automountServiceAccountToken": False,
        "containers": [
            {
                "name": "embedding",
                "securityContext": {
                    "allowPrivilegeEscalation": False,
                },
            }
        ],
    }


def test_secure_workload():
    assert validate_workload_identity(
        secure_spec()
    ) == []


def test_default_service_account():
    spec = secure_spec()
    spec["serviceAccountName"] = "default"

    assert validate_workload_identity(spec)


def test_missing_service_account():
    spec = secure_spec()
    del spec["serviceAccountName"]

    assert validate_workload_identity(spec)


def test_automatic_token_mounting():
    spec = secure_spec()
    spec["automountServiceAccountToken"] = True

    assert validate_workload_identity(spec)


def test_missing_token_policy():
    spec = secure_spec()
    del spec["automountServiceAccountToken"]

    assert validate_workload_identity(spec)


def test_static_credentials():
    spec = secure_spec()

    spec["containers"][0]["env"] = [
        {
            "name": "AWS_SECRET_ACCESS_KEY",
            "value": "synthetic-test-value",
        }
    ]

    violations = validate_workload_identity(spec)

    assert violations
    assert "synthetic-test-value" not in str(violations)


def test_privileged_container():
    spec = secure_spec()

    spec["containers"][0]["securityContext"][
        "privileged"
    ] = True

    assert validate_workload_identity(spec)


def test_host_network():
    spec = secure_spec()
    spec["hostNetwork"] = True

    assert validate_workload_identity(spec)


def test_privilege_escalation():
    spec = secure_spec()

    spec["containers"][0]["securityContext"][
        "allowPrivilegeEscalation"
    ] = True

    assert validate_workload_identity(spec)


def test_init_container_credentials():
    spec = secure_spec()

    spec["initContainers"] = [
        {
            "name": "init",
            "env": [
                {"name": "AZURE_CLIENT_SECRET"}
            ],
        }
    ]

    assert validate_workload_identity(spec)


def test_bulk_environment_import():
    spec = secure_spec()

    spec["containers"][0]["envFrom"] = [
        {
            "secretRef": {
                "name": "example-secret"
            }
        }
    ]

    assert validate_workload_identity(spec)

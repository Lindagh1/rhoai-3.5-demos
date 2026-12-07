#!/usr/bin/env python3
"""Share existing demo projects with the existing demo team; no new identity."""
import argparse
import json
import subprocess


def oc(*args, payload=None):
    result = subprocess.run(
        ["oc", *args], input=json.dumps(payload) if payload is not None else None,
        text=True, capture_output=True, check=True,
    )
    return result.stdout.strip()


def binding(project, group):
    return {
        "apiVersion": "rbac.authorization.k8s.io/v1",
        "kind": "RoleBinding",
        "metadata": {
            "name": "demo-data-scientists",
            "namespace": project,
            "labels": {"opendatahub.io/dashboard": "true"},
        },
        "subjects": [{"kind": "Group", "apiGroup": "rbac.authorization.k8s.io", "name": group}],
        "roleRef": {"kind": "ClusterRole", "apiGroup": "rbac.authorization.k8s.io", "name": "edit"},
    }


def main():
    parser = argparse.ArgumentParser(description="Partager les projets avec le compte data scientist existant.")
    parser.add_argument("--project", action="append", help="Projet existant ; répétable. Défaut : ventes-du-magasin.")
    parser.add_argument("--group", default="demo-team")
    parser.add_argument("--user", default="demo-user")
    args = parser.parse_args()
    projects = list(dict.fromkeys(args.project or ["ventes-du-magasin"]))
    print("Cluster sélectionné :", oc("whoami", "--show-server"))
    group = json.loads(oc("get", "group", args.group, "-o", "json"))
    if args.user not in (group.get("users") or []):
        raise SystemExit(f"{args.user} doit déjà appartenir à {args.group}. Préparer d'abord l'identité MaaS.")
    # Check every target before changing anything. Never create a misspelled project.
    for project in projects:
        oc("get", "project", project, "-o", "name")
        existing = oc("get", "rolebinding", "demo-data-scientists", "-n", project,
                      "--ignore-not-found", "-o", "json")
        if existing and json.loads(existing)["roleRef"] != binding(project, args.group)["roleRef"]:
            raise SystemExit(f"{project} : liaison existante avec un autre rôle ; conservée sans modification.")
    for project in projects:
        print(oc("apply", "-f", "-", payload=binding(project, args.group)))
    print(f"Accès Contributor (edit) pour {args.group} : {', '.join(projects)}.")
    print("Aucun rôle global ajouté. Les droits MaaS existants sont conservés.")
    print("Se reconnecter dans une fenêtre privée pour vérifier le compte et ses projets.")


if __name__ == "__main__":
    main()

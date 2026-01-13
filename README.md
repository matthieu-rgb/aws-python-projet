# CreativeFlow - Systeme de gestion documentaire AWS

Projet de deploiement d'une infrastructure AWS avec Python boto3.

## Description

Application web Flask deployee sur EC2 permettant de gerer des documents dans S3 avec des controles d'acces IAM.

## Architecture
```
                    ┌─────────────────┐
                    │   Application   │
                    │     Flask       │
                    └────────┬────────┘
                             │
                    ┌────────▼────────┐
                    │   Instance EC2  │
                    │  (Role IAM)     │
                    └────────┬────────┘
                             │
                    ┌────────▼────────┐
                    │    Bucket S3    │
                    │  creativeflow   │
                    └─────────────────┘
```

## Structure S3
```
creativeflow-docs/
├── uploads/
│   ├── drafts/
│   ├── final/
│   └── client-assets/
└── app-logs/
```

## Roles IAM

| Role | Acces |
|------|-------|
| Developer | Tout le bucket (uploads + app-logs) |
| Contributor | Seulement uploads/ |

## Fichiers

| Fichier | Description |
|---------|-------------|
| creativeflow.py | Script de deploiement boto3 |
| app.py | Application Flask |
| developer-policy.json | Policy IAM Developer |
| contributor-policy.json | Policy IAM Contributor |
| trust-policy.json | Trust policy pour EC2 |

## Deploiement

### Prerequis

- Python 3
- AWS CLI configure
- Compte AWS

### Installation
```bash
python3 -m venv venv
source venv/bin/activate
pip install boto3
```

### Execution
```bash
python3 creativeflow.py
```

## Technologies

- Python 3
- boto3
- Flask
- AWS (S3, IAM, EC2)

## Auteur

Matthieu - Formation Jedha Cybersecurite

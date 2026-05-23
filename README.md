# TP LocalStack Debutant - Streamlit, boto3, S3, DynamoDB et SQS

## Description du projet

Ce projet est un laboratoire local pour apprendre a gerer une infrastructure AWS simulee avec Terraform, LocalStack et Streamlit.

Terraform cree les ressources d'infrastructure :

- un bucket S3 pour les fichiers ;
- une table DynamoDB pour les etudiants ;
- une file SQS pour les messages.

Streamlit sert d'interface de validation. L'application ne cree pas l'infrastructure : elle verifie que les ressources Terraform existent, puis permet de les manipuler avec `boto3`.

Objectif principal :

```text
Ajouter une ressource AWS avec Terraform, appliquer le plan, exposer les outputs, puis valider la ressource dans une interface Streamlit.
```

Ce projet fonctionne entierement en local. Aucun compte AWS reel n'est utilise.

Ce projet crée une interface web Streamlit avec quatre pages :

1. Dashboard
2. S3 — Fichiers
3. DynamoDB — Étudiants
4. SQS — Messages
5. À propos

L'application utilise `boto3` pour communiquer avec LocalStack sur :

```text
http://localhost:4566
```

Terraform crée l'infrastructure. Streamlit utilise uniquement les ressources déjà créées.

## Structure du projet

```text
terraform-localstack-debutant/
│
├── .env
├── .env.example
├── .gitignore
├── docker-compose.yml
├── requirements.txt
├── app.py
│
└── terraform/
    ├── provider.tf
    ├── variables.tf
    ├── main.tf
    └── outputs.tf
```

## Ressources créées par Terraform

Terraform crée :

- un bucket S3 nommé `tp-streamlit-localstack-bucket`
- la versioning S3 activée
- le chiffrement S3 AES-256 activé
- une table DynamoDB nommee `students`
- une cle primaire DynamoDB `student_id`
- une file SQS nommee `tp-streamlit-localstack-queue`

## Configuration

Le fichier `.env` contient la configuration locale :

```text
LOCALSTACK_ENDPOINT_URL=http://localhost:4566
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=test
AWS_SECRET_ACCESS_KEY=test
S3_BUCKET_NAME=tp-streamlit-localstack-bucket
DYNAMODB_TABLE_NAME=students
SQS_QUEUE_NAME=tp-streamlit-localstack-queue
```

Le fichier `.env` ne doit pas être envoyé sur GitHub. Le fichier `.env.example` sert de modèle.

## Étape 1 - Démarrer LocalStack

Depuis le dossier du TP :

```powershell
cd C:\Users\azulr\LocalStack_TP1\terraform-localstack-debutant
docker compose up -d
```

Vérifier que LocalStack est démarré :

```powershell
docker compose ps
```

Résultat attendu :

```text
localstack   Up ... (healthy)   0.0.0.0:4566->4566/tcp
```

Tester le endpoint LocalStack :

```powershell
curl.exe -s http://localhost:4566/_localstack/health
```

Les services importants sont :

```text
s3
dynamodb
sqs
sts
```

## Étape 2 - Installer les dépendances Python

Depuis le dossier du TP :

```powershell
cd C:\Users\azulr\LocalStack_TP1\terraform-localstack-debutant
pip install -r requirements.txt
```

## Étape 3 - Créer l'infrastructure avec Terraform

Depuis le dossier Terraform :

```powershell
cd C:\Users\azulr\LocalStack_TP1\terraform-localstack-debutant\terraform
..\..\.tools\terraform-1.5.7\terraform.exe init
..\..\.tools\terraform-1.5.7\terraform.exe validate
..\..\.tools\terraform-1.5.7\terraform.exe plan
..\..\.tools\terraform-1.5.7\terraform.exe apply
```

Quand Terraform demande une confirmation, taper :

```text
yes
```

Résultat attendu :

```text
Apply complete!
```

Les outputs attendus ressemblent à ceci :

```text
s3_bucket_name       = "tp-streamlit-localstack-bucket"
dynamodb_table_name = "students"
localstack_endpoint = "http://localhost:4566"
sqs_queue_name      = "tp-streamlit-localstack-queue"
sqs_queue_url       = "http://sqs.us-east-1.localhost.localstack.cloud:4566/000000000000/tp-streamlit-localstack-queue"
sqs_queue_arn       = "arn:aws:sqs:us-east-1:000000000000:tp-streamlit-localstack-queue"
```

## Étape 4 - Lancer Streamlit

Ne lancez pas Streamlit avant que LocalStack et Terraform soient prêts.

Depuis le dossier du TP :

```powershell
cd C:\Users\azulr\LocalStack_TP1\terraform-localstack-debutant
streamlit run app.py
```

Ouvrir ensuite :

```text
http://localhost:8501
```

## Page Dashboard

La page Dashboard permet de vérifier :

- si LocalStack répond
- si le bucket S3 existe
- si la table DynamoDB existe
- si la file SQS existe
- quelle configuration est utilisée
- l'état brut retourné par LocalStack

## Page S3 — Fichiers

La page S3 permet de :

- envoyer un fichier vers S3
- lister les fichiers dans le bucket
- télécharger un fichier
- supprimer un fichier

Le bucket utilisé est défini dans `.env` :

```text
S3_BUCKET_NAME=tp-streamlit-localstack-bucket
```

## Page DynamoDB — Étudiants

La page DynamoDB permet de :

- ajouter un étudiant
- afficher les étudiants dans un tableau
- supprimer un étudiant

La table utilisée est définie dans `.env` :

```text
DYNAMODB_TABLE_NAME=students
```

## Page SQS — Messages

La page SQS permet de :

- verifier que la file SQS existe
- envoyer un message dans la file
- lire les messages disponibles
- supprimer un message lu
- voir les outputs Terraform lies a SQS

La file utilisee est definie dans `.env` :

```text
SQS_QUEUE_NAME=tp-streamlit-localstack-queue
```

Les outputs Terraform affiches dans Streamlit sont :

```text
sqs_queue_name
sqs_queue_url
sqs_queue_arn
```

Chaque étudiant contient :

- `student_id`
- `first_name`
- `last_name`
- `email`
- `program`

## Page À propos

La page À propos explique :

- le rôle de Streamlit
- le rôle de boto3
- le rôle de LocalStack
- le rôle de Terraform
- l'architecture générale du TP

## Tests rapides avec AWS CLI

Lister les buckets :

```powershell
aws s3 ls --endpoint-url http://localhost:4566
```

Lister les fichiers du bucket :

```powershell
aws s3 ls s3://tp-streamlit-localstack-bucket --endpoint-url http://localhost:4566
```

Vérifier la table DynamoDB :

```powershell
aws dynamodb describe-table --table-name students --endpoint-url http://localhost:4566
```

Lister les files SQS :

```powershell
aws sqs list-queues --endpoint-url http://localhost:4566
```

Envoyer un message SQS :

```powershell
aws sqs send-message --queue-url "http://sqs.us-east-1.localhost.localstack.cloud:4566/000000000000/tp-streamlit-localstack-queue" --message-body "Message de test TP3" --endpoint-url http://localhost:4566
```

Lire les messages SQS :

```powershell
aws sqs receive-message --queue-url "http://sqs.us-east-1.localhost.localstack.cloud:4566/000000000000/tp-streamlit-localstack-queue" --endpoint-url http://localhost:4566
```

## TP 3 - Changements appliques

Fichiers Terraform modifies :

- `terraform/provider.tf`
  - ajout de l'endpoint `sqs`
- `terraform/variables.tf`
  - ajout de `sqs_queue_name`
- `terraform/main.tf`
  - ajout de la ressource `aws_sqs_queue.messages`
- `terraform/outputs.tf`
  - ajout de `sqs_queue_name`
  - ajout de `sqs_queue_url`
  - ajout de `sqs_queue_arn`

Fichiers applicatifs modifies :

- `.env`
  - ajout de `SQS_QUEUE_NAME`
- `.env.example`
  - ajout de `SQS_QUEUE_NAME`
- `docker-compose.yml`
  - ajout du service LocalStack `sqs`
- `app.py`
  - ajout du client boto3 SQS
  - ajout du test d'existence de la file
  - ajout de la page `SQS - Messages`
  - ajout des indicateurs SQS dans le dashboard

Commandes Terraform executees :

```powershell
cd C:\Users\azulr\LocalStack_TP1\terraform-localstack-debutant\terraform
..\..\.tools\terraform-1.5.7\terraform.exe fmt
..\..\.tools\terraform-1.5.7\terraform.exe validate
..\..\.tools\terraform-1.5.7\terraform.exe plan
..\..\.tools\terraform-1.5.7\terraform.exe apply
```

Resultat attendu du plan pour le TP 3 :

```text
aws_sqs_queue.messages will be created
Plan: 1 to add, 0 to change, 0 to destroy.
```

Si LocalStack a ete redemarre sans persistence, il est normal que Terraform recreate aussi S3 et DynamoDB :

```text
Plan: 5 to add, 0 to change, 0 to destroy.
```

Validation effectuee :

```text
terraform validate: Success
LocalStack health: sqs available
aws sqs list-queues: queue visible
boto3 send_message: OK
boto3 receive_message: OK
Streamlit: HTTP 200 sur http://localhost:8501
```

Captures d'ecran recommandees :

- `terraform plan` montrant `aws_sqs_queue.messages`
- `terraform apply` montrant les outputs SQS
- Dashboard Streamlit avec SQS en `OK`
- Page `SQS - Messages` avec les outputs Terraform
- Message envoye et message lu dans Streamlit

## Nettoyage

Quand le test est terminé :

```powershell
cd C:\Users\azulr\LocalStack_TP1\terraform-localstack-debutant\terraform
..\..\.tools\terraform-1.5.7\terraform.exe destroy
```

Quand Terraform demande une confirmation, taper :

```text
yes
```

## Rappels importants

- Ne commencez pas Streamlit si LocalStack n'est pas démarré.
- Ne détruisez pas les ressources avant de tester l'application.
- Streamlit ne crée pas l'infrastructure.
- Streamlit utilise les ressources déjà créées.
- Le fichier `.env` ne doit jamais être envoyé sur GitHub.
- Les clés AWS utilisées ici sont fictives : `test / test`.
- L'endpoint LocalStack utilisé est `http://localhost:4566`.
- Les captures d'écran doivent montrer l'interface web et les résultats.

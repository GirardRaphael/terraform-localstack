import json
import os
import uuid
import urllib.error
import urllib.request
from io import BytesIO

import streamlit as st
from dotenv import load_dotenv

try:
    import boto3
    from botocore.config import Config
    from botocore.exceptions import ClientError, EndpointConnectionError
except ModuleNotFoundError:
    boto3 = None
    Config = None
    ClientError = Exception
    EndpointConnectionError = Exception


load_dotenv()

LOCALSTACK_ENDPOINT_URL = os.getenv("LOCALSTACK_ENDPOINT_URL", "http://localhost:4566").rstrip("/")
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID", "test")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY", "test")
S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME", "tp-streamlit-localstack-bucket")
DYNAMODB_TABLE_NAME = os.getenv("DYNAMODB_TABLE_NAME", "students")
SQS_QUEUE_NAME = os.getenv("SQS_QUEUE_NAME", "tp-streamlit-localstack-queue")


st.set_page_config(
    page_title="TP LocalStack",
    page_icon="LS",
    layout="wide",
    initial_sidebar_state="expanded",
)


def inject_css():
    st.markdown(
        """
        <style>
        :root {
            --ink: #16191f;
            --panel: #232f3e;
            --orange: #ff9900;
            --green: #037f0c;
            --red: #d13212;
            --border: #d5dbdb;
            --bg: #f2f3f3;
            --muted: #5f6b7a;
        }
        .stApp { background: var(--bg); color: var(--ink); }
        [data-testid="stSidebar"] { background: var(--panel); }
        [data-testid="stSidebar"] * { color: #f2f3f3; }
        [data-testid="stSidebar"] .stButton > button {
            background: #31465f; border: 1px solid #6b7280; color: #fff;
        }
        .block-container { padding-top: 1.2rem; max-width: 1380px; }
        .topbar {
            background: var(--ink); color: #fff; padding: 13px 18px;
            border-bottom: 3px solid var(--orange); display: flex;
            align-items: center; justify-content: space-between; gap: 16px;
            margin-bottom: 16px;
        }
        .brand { font-weight: 700; font-size: 18px; }
        .service { color: #d5dbdb; font-size: 13px; }
        .pill {
            border: 1px solid #687078; background: #232f3e; color: #fff;
            padding: 5px 10px; font-size: 12px; white-space: nowrap;
        }
        .page-title { font-size: 25px; font-weight: 700; margin-bottom: 2px; }
        .page-subtitle { color: var(--muted); font-size: 14px; margin-bottom: 16px; }
        .panel {
            background: #fff; border: 1px solid var(--border); border-radius: 2px;
            padding: 16px; margin-bottom: 14px;
        }
        .panel h3 { font-size: 18px; margin: 0 0 10px 0; }
        .ok { color: var(--green); font-weight: 700; }
        .bad { color: var(--red); font-weight: 700; }
        .warn { color: #b7791f; font-weight: 700; }
        .muted { color: var(--muted); font-size: 13px; }
        div[data-testid="stMetric"] {
            background: #fff; border: 1px solid var(--border);
            border-radius: 2px; padding: 12px;
        }
        .stButton > button, .stDownloadButton > button {
            border-radius: 2px; border: 1px solid #7d8998;
            min-height: 36px; font-weight: 600;
        }
        .stButton > button[kind="primary"] {
            background: var(--orange); color: var(--ink); border-color: #ec7211;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


@st.cache_resource(show_spinner=False)
def s3_client():
    return boto3.client(
        "s3",
        endpoint_url=LOCALSTACK_ENDPOINT_URL,
        region_name=AWS_REGION,
        aws_access_key_id=AWS_ACCESS_KEY_ID,
        aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
        config=Config(s3={"addressing_style": "path"}),
    )


@st.cache_resource(show_spinner=False)
def dynamodb_resource():
    return boto3.resource(
        "dynamodb",
        endpoint_url=LOCALSTACK_ENDPOINT_URL,
        region_name=AWS_REGION,
        aws_access_key_id=AWS_ACCESS_KEY_ID,
        aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
    )


@st.cache_resource(show_spinner=False)
def dynamodb_client():
    return boto3.client(
        "dynamodb",
        endpoint_url=LOCALSTACK_ENDPOINT_URL,
        region_name=AWS_REGION,
        aws_access_key_id=AWS_ACCESS_KEY_ID,
        aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
    )


@st.cache_resource(show_spinner=False)
def sqs_client():
    return boto3.client(
        "sqs",
        endpoint_url=LOCALSTACK_ENDPOINT_URL,
        region_name=AWS_REGION,
        aws_access_key_id=AWS_ACCESS_KEY_ID,
        aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
    )


def get_health():
    try:
        with urllib.request.urlopen(f"{LOCALSTACK_ENDPOINT_URL}/_localstack/health", timeout=3) as response:
            return json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        return {"error": str(exc)}


def is_localstack_ok(health):
    return "error" not in health


def bucket_exists():
    try:
        s3_client().head_bucket(Bucket=S3_BUCKET_NAME)
        return True, "Bucket trouve"
    except EndpointConnectionError:
        return False, "LocalStack ne repond pas"
    except ClientError as exc:
        return False, exc.response.get("Error", {}).get("Code", "Erreur S3")


def table_exists():
    try:
        response = dynamodb_client().describe_table(TableName=DYNAMODB_TABLE_NAME)
        return True, response["Table"]["TableStatus"]
    except EndpointConnectionError:
        return False, "LocalStack ne repond pas"
    except ClientError as exc:
        return False, exc.response.get("Error", {}).get("Code", "Erreur DynamoDB")


def queue_url():
    response = sqs_client().get_queue_url(QueueName=SQS_QUEUE_NAME)
    return response["QueueUrl"]


def queue_exists():
    try:
        url = queue_url()
        attributes = sqs_client().get_queue_attributes(
            QueueUrl=url,
            AttributeNames=["QueueArn", "ApproximateNumberOfMessages", "ApproximateNumberOfMessagesNotVisible"],
        )
        return True, attributes.get("Attributes", {})
    except EndpointConnectionError:
        return False, {"error": "LocalStack ne repond pas"}
    except ClientError as exc:
        return False, {"error": exc.response.get("Error", {}).get("Code", "Erreur SQS")}


def list_s3_files():
    response = s3_client().list_objects_v2(Bucket=S3_BUCKET_NAME)
    return sorted(response.get("Contents", []), key=lambda item: item["Key"])


def upload_s3_file(uploaded_file, key):
    s3_client().put_object(
        Bucket=S3_BUCKET_NAME,
        Key=key,
        Body=uploaded_file.getvalue(),
        ContentType=uploaded_file.type or "application/octet-stream",
    )


def delete_s3_file(key):
    s3_client().delete_object(Bucket=S3_BUCKET_NAME, Key=key)


def get_s3_file(key):
    response = s3_client().get_object(Bucket=S3_BUCKET_NAME, Key=key)
    return response["Body"].read(), response.get("ContentType", "application/octet-stream")


def students_table():
    return dynamodb_resource().Table(DYNAMODB_TABLE_NAME)


def add_student(first_name, last_name, email, program):
    item = {
        "student_id": str(uuid.uuid4()),
        "first_name": first_name.strip(),
        "last_name": last_name.strip(),
        "email": email.strip(),
        "program": program.strip(),
    }
    students_table().put_item(Item=item)
    return item


def list_students():
    response = students_table().scan()
    students = response.get("Items", [])
    while "LastEvaluatedKey" in response:
        response = students_table().scan(ExclusiveStartKey=response["LastEvaluatedKey"])
        students.extend(response.get("Items", []))
    return sorted(students, key=lambda item: (item.get("last_name", ""), item.get("first_name", "")))


def delete_student(student_id):
    students_table().delete_item(Key={"student_id": student_id})


def send_sqs_message(message_body):
    return sqs_client().send_message(QueueUrl=queue_url(), MessageBody=message_body)


def receive_sqs_messages(max_messages=5):
    response = sqs_client().receive_message(
        QueueUrl=queue_url(),
        MaxNumberOfMessages=max_messages,
        WaitTimeSeconds=1,
        AttributeNames=["All"],
        MessageAttributeNames=["All"],
    )
    return response.get("Messages", [])


def delete_sqs_message(receipt_handle):
    sqs_client().delete_message(QueueUrl=queue_url(), ReceiptHandle=receipt_handle)


def format_size(size):
    value = float(size)
    for unit in ["B", "KB", "MB", "GB"]:
        if value < 1024 or unit == "GB":
            return f"{value:.1f} {unit}" if unit != "B" else f"{int(value)} B"
        value /= 1024
    return f"{size} B"


def show_topbar():
    st.markdown(
        f"""
        <div class="topbar">
            <div>
                <div class="brand">LocalStack Console</div>
                <div class="service">TP - Terraform, Streamlit, boto3, S3, DynamoDB et SQS</div>
            </div>
            <div class="pill">Region: {AWS_REGION}</div>
            <div class="pill">Endpoint: {LOCALSTACK_ENDPOINT_URL}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def page_title(title, subtitle):
    st.markdown(f'<div class="page-title">{title}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="page-subtitle">{subtitle}</div>', unsafe_allow_html=True)


def status_html(label, ok, detail):
    css_class = "ok" if ok else "bad"
    return f'{label}: <span class="{css_class}">{detail}</span>'


def stop_if_missing_infra(localstack_ok, s3_ok, dynamodb_ok, sqs_ok=False, require_sqs=False):
    if not localstack_ok:
        st.error("LocalStack ne repond pas. Demarrez LocalStack avant d'utiliser l'application.")
        st.stop()
    if not s3_ok or not dynamodb_ok or (require_sqs and not sqs_ok):
        st.warning("Infrastructure incomplete. Executez Terraform avant de tester cette page.")


inject_css()

if boto3 is None:
    st.error("Dependances manquantes. Executez: pip install -r requirements.txt")
    st.stop()

health = get_health()
localstack_ok = is_localstack_ok(health)
s3_ok, s3_status = bucket_exists() if localstack_ok else (False, "Non teste")
dynamodb_ok, dynamodb_status = table_exists() if localstack_ok else (False, "Non teste")
sqs_ok, sqs_info = queue_exists() if localstack_ok else (False, {"error": "Non teste"})
sqs_status = "Queue trouvee" if sqs_ok else sqs_info.get("error", "Erreur SQS")

with st.sidebar:
    st.markdown("### Navigation")
    page = st.radio(
        "Pages",
        ["Dashboard", "S3 - Fichiers", "DynamoDB - Etudiants", "SQS - Messages", "A propos"],
        label_visibility="collapsed",
    )
    st.divider()
    st.markdown("### Ressources")
    st.caption(f"Bucket S3: `{S3_BUCKET_NAME}`")
    st.caption(f"Table DynamoDB: `{DYNAMODB_TABLE_NAME}`")
    st.caption(f"File SQS: `{SQS_QUEUE_NAME}`")
    if st.button("Rafraichir", use_container_width=True):
        st.rerun()

show_topbar()

if page == "Dashboard":
    page_title(
        "Dashboard",
        "Validation visuelle de LocalStack, S3, DynamoDB, SQS et de la configuration active.",
    )

    metric_cols = st.columns(4)
    metric_cols[0].metric("LocalStack", "OK" if localstack_ok else "Erreur")
    metric_cols[1].metric("Bucket S3", "OK" if s3_ok else "Absent")
    metric_cols[2].metric("Table DynamoDB", "OK" if dynamodb_ok else "Absente")
    metric_cols[3].metric("File SQS", "OK" if sqs_ok else "Absente")

    left, right = st.columns([1, 1])
    with left:
        st.markdown('<div class="panel"><h3>Tests de connexion</h3>', unsafe_allow_html=True)
        st.markdown(status_html("LocalStack", localstack_ok, "Repond" if localstack_ok else "Ne repond pas"), unsafe_allow_html=True)
        st.markdown(status_html("Bucket S3", s3_ok, s3_status), unsafe_allow_html=True)
        st.markdown(status_html("Table DynamoDB", dynamodb_ok, dynamodb_status), unsafe_allow_html=True)
        st.markdown(status_html("File SQS", sqs_ok, sqs_status), unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown('<div class="panel"><h3>Configuration utilisee</h3>', unsafe_allow_html=True)
        st.code(
            "\n".join(
                [
                    f"LOCALSTACK_ENDPOINT_URL={LOCALSTACK_ENDPOINT_URL}",
                    f"AWS_REGION={AWS_REGION}",
                    f"AWS_ACCESS_KEY_ID={AWS_ACCESS_KEY_ID}",
                    "AWS_SECRET_ACCESS_KEY=***",
                    f"S3_BUCKET_NAME={S3_BUCKET_NAME}",
                    f"DYNAMODB_TABLE_NAME={DYNAMODB_TABLE_NAME}",
                    f"SQS_QUEUE_NAME={SQS_QUEUE_NAME}",
                ]
            ),
            language="text",
        )
        st.markdown("</div>", unsafe_allow_html=True)

    if sqs_ok:
        st.markdown('<div class="panel"><h3>Attributs SQS</h3>', unsafe_allow_html=True)
        st.json(sqs_info)
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="panel"><h3>Etat LocalStack</h3>', unsafe_allow_html=True)
    st.json(health)
    st.markdown("</div>", unsafe_allow_html=True)

elif page == "S3 - Fichiers":
    page_title("S3 - Fichiers", "Envoyer, lister, telecharger et supprimer des fichiers dans le bucket S3.")
    stop_if_missing_infra(localstack_ok, s3_ok, dynamodb_ok)

    upload_col, list_col = st.columns([1, 2])
    with upload_col:
        st.markdown('<div class="panel"><h3>Envoyer un fichier</h3>', unsafe_allow_html=True)
        uploaded_file = st.file_uploader("Fichier")
        if uploaded_file:
            object_key = st.text_input("Nom dans S3", value=uploaded_file.name)
            if st.button("Envoyer vers S3", type="primary", disabled=not object_key, use_container_width=True):
                try:
                    upload_s3_file(uploaded_file, object_key.strip())
                    st.success(f"Fichier envoye: {object_key.strip()}")
                    st.rerun()
                except Exception as exc:
                    st.error(str(exc))
        else:
            st.caption("Choisissez un fichier pour activer l'envoi.")
        st.markdown("</div>", unsafe_allow_html=True)

    with list_col:
        st.markdown('<div class="panel"><h3>Fichiers dans S3</h3>', unsafe_allow_html=True)
        try:
            files = list_s3_files()
        except Exception as exc:
            st.error(str(exc))
            files = []
        if not files:
            st.info("Aucun fichier dans le bucket.")
        else:
            rows = [{"Nom": item["Key"], "Taille": format_size(item.get("Size", 0)), "Derniere modification": item.get("LastModified")} for item in files]
            st.dataframe(rows, hide_index=True, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    if files:
        st.markdown('<div class="panel"><h3>Actions fichier</h3>', unsafe_allow_html=True)
        selected_key = st.selectbox("Fichier selectionne", [item["Key"] for item in files])
        action_cols = st.columns([1, 1, 2])
        with action_cols[0]:
            try:
                data, content_type = get_s3_file(selected_key)
                st.download_button("Telecharger", data=BytesIO(data), file_name=os.path.basename(selected_key) or selected_key, mime=content_type, use_container_width=True)
            except Exception as exc:
                st.error(str(exc))
        with action_cols[1]:
            if st.button("Supprimer", use_container_width=True):
                try:
                    delete_s3_file(selected_key)
                    st.success(f"Fichier supprime: {selected_key}")
                    st.rerun()
                except Exception as exc:
                    st.error(str(exc))
        with action_cols[2]:
            st.caption(f"s3://{S3_BUCKET_NAME}/{selected_key}")
        st.markdown("</div>", unsafe_allow_html=True)

elif page == "DynamoDB - Etudiants":
    page_title("DynamoDB - Etudiants", "Ajouter, afficher et supprimer des etudiants dans la table DynamoDB.")
    stop_if_missing_infra(localstack_ok, s3_ok, dynamodb_ok)

    form_col, table_col = st.columns([1, 2])
    with form_col:
        st.markdown('<div class="panel"><h3>Ajouter un etudiant</h3>', unsafe_allow_html=True)
        with st.form("student_form", clear_on_submit=True):
            first_name = st.text_input("Prenom")
            last_name = st.text_input("Nom")
            email = st.text_input("Courriel")
            program = st.text_input("Programme", placeholder="Cloud, DevOps, Data...")
            submitted = st.form_submit_button("Ajouter", type="primary", use_container_width=True)
        if submitted:
            if not first_name.strip() or not last_name.strip() or not email.strip():
                st.warning("Le prenom, le nom et le courriel sont obligatoires.")
            else:
                try:
                    student = add_student(first_name, last_name, email, program)
                    st.success(f"Etudiant ajoute: {student['student_id']}")
                    st.rerun()
                except Exception as exc:
                    st.error(str(exc))
        st.markdown("</div>", unsafe_allow_html=True)

    with table_col:
        st.markdown('<div class="panel"><h3>Liste des etudiants</h3>', unsafe_allow_html=True)
        try:
            students = list_students()
        except Exception as exc:
            st.error(str(exc))
            students = []
        if not students:
            st.info("Aucun etudiant dans la table.")
        else:
            rows = [{"ID": item.get("student_id", ""), "Prenom": item.get("first_name", ""), "Nom": item.get("last_name", ""), "Courriel": item.get("email", ""), "Programme": item.get("program", "")} for item in students]
            st.dataframe(rows, hide_index=True, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    if students:
        st.markdown('<div class="panel"><h3>Supprimer un etudiant</h3>', unsafe_allow_html=True)
        labels = {f"{item.get('first_name', '')} {item.get('last_name', '')} - {item.get('student_id', '')}": item["student_id"] for item in students}
        selected_label = st.selectbox("Etudiant selectionne", list(labels.keys()))
        if st.button("Supprimer l'etudiant"):
            try:
                delete_student(labels[selected_label])
                st.success("Etudiant supprime.")
                st.rerun()
            except Exception as exc:
                st.error(str(exc))
        st.markdown("</div>", unsafe_allow_html=True)

elif page == "SQS - Messages":
    page_title("SQS - Messages", "Verifier la file SQS, envoyer un message, lire les messages et supprimer un message lu.")
    stop_if_missing_infra(localstack_ok, s3_ok, dynamodb_ok, sqs_ok=sqs_ok, require_sqs=True)

    top_cols = st.columns(3)
    top_cols[0].metric("File SQS", "OK" if sqs_ok else "Absente")
    top_cols[1].metric("Messages visibles", sqs_info.get("ApproximateNumberOfMessages", "0") if sqs_ok else "0")
    top_cols[2].metric("Messages en cours", sqs_info.get("ApproximateNumberOfMessagesNotVisible", "0") if sqs_ok else "0")

    if sqs_ok:
        st.markdown('<div class="panel"><h3>Outputs Terraform lies a SQS</h3>', unsafe_allow_html=True)
        st.code(
            "\n".join(
                [
                    f"sqs_queue_name = {SQS_QUEUE_NAME}",
                    f"sqs_queue_url  = {queue_url()}",
                    f"sqs_queue_arn  = {sqs_info.get('QueueArn', '')}",
                ]
            ),
            language="text",
        )
        st.markdown("</div>", unsafe_allow_html=True)

    send_col, receive_col = st.columns([1, 2])
    with send_col:
        st.markdown('<div class="panel"><h3>Envoyer un message</h3>', unsafe_allow_html=True)
        message_body = st.text_area("Corps du message", placeholder="Exemple: traiter le fichier uploads/sample-upload.txt")
        if st.button("Envoyer dans SQS", type="primary", disabled=not message_body.strip(), use_container_width=True):
            try:
                response = send_sqs_message(message_body.strip())
                st.success(f"Message envoye: {response.get('MessageId')}")
                st.rerun()
            except Exception as exc:
                st.error(str(exc))
        st.markdown("</div>", unsafe_allow_html=True)

    with receive_col:
        st.markdown('<div class="panel"><h3>Lire les messages disponibles</h3>', unsafe_allow_html=True)
        if st.button("Recevoir les messages", use_container_width=True):
            try:
                st.session_state["received_messages"] = receive_sqs_messages()
            except Exception as exc:
                st.error(str(exc))
        messages = st.session_state.get("received_messages", [])
        if not messages:
            st.info("Aucun message lu pour le moment. Cliquez sur Recevoir les messages.")
        else:
            rows = [{"MessageId": item.get("MessageId", ""), "Body": item.get("Body", ""), "ReceiptHandle": item.get("ReceiptHandle", "")[:24] + "..."} for item in messages]
            st.dataframe(rows, hide_index=True, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    messages = st.session_state.get("received_messages", [])
    if messages:
        st.markdown('<div class="panel"><h3>Supprimer un message lu</h3>', unsafe_allow_html=True)
        labels = {f"{item.get('MessageId', '')} - {item.get('Body', '')[:60]}": item.get("ReceiptHandle", "") for item in messages}
        selected_message = st.selectbox("Message selectionne", list(labels.keys()))
        if st.button("Supprimer le message"):
            try:
                delete_sqs_message(labels[selected_message])
                st.success("Message supprime de la file.")
                st.session_state["received_messages"] = []
                st.rerun()
            except Exception as exc:
                st.error(str(exc))
        st.markdown("</div>", unsafe_allow_html=True)

else:
    page_title("A propos", "Resume du TP, de l'architecture et des responsabilites entre Terraform et Streamlit.")
    st.markdown(
        """
        <div class="panel">
        <h3>Objectif</h3>
        <p>Cette application valide une infrastructure locale creee avec Terraform et LocalStack.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown('<div class="panel"><h3>Architecture</h3>', unsafe_allow_html=True)
    st.code(
        """Utilisateur
  |
  v
Interface Streamlit
  |
  v
Code Python avec boto3
  |
  v
LocalStack : http://localhost:4566
  |
  +--> Bucket S3 cree par Terraform
  +--> Table DynamoDB creee par Terraform
  +--> File SQS creee par Terraform""",
        language="text",
    )
    st.markdown("</div>", unsafe_allow_html=True)
    st.markdown('<div class="panel"><h3>Regles importantes</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        - Terraform cree l'infrastructure.
        - Streamlit valide l'infrastructure et manipule les donnees de test.
        - LocalStack doit etre demarre avant Streamlit.
        - Le fichier `.env` ne doit pas etre envoye sur GitHub.
        - Les cles `test / test` sont fictives et uniquement locales.
        - Chaque nouvelle ressource Terraform doit etre visible dans le dashboard Streamlit.
        """,
    )
    st.markdown("</div>", unsafe_allow_html=True)

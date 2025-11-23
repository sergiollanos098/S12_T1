import boto3
import uuid
import os
import json
import traceback
from datetime import datetime

def lambda_handler(event, context):
    try:
        # ============================
        # 1) LOG DE ENTRADA
        # ============================
        log_in = {
            "tipo": "INFO",
            "log_datos": {
                "mensaje": "Evento recibido en CrearPelicula",
                "event": event,
                "timestamp": datetime.utcnow().isoformat() + "Z"
            }
        }
        print(json.dumps(log_in, ensure_ascii=False, separators=(',', ':')))

        # ============================
        # 2) PARSEAR BODY
        # ============================
        body = event.get("body", {})

        # Si body es string (caso API Gateway), parsearlo
        if isinstance(body, str):
            body = json.loads(body)

        tenant_id = body["tenant_id"]
        pelicula_datos = body["pelicula_datos"]

        # ============================
        # 3) ARMAR ITEM PARA DYNAMODB
        # ============================
        nombre_tabla = os.environ["TABLE_NAME"]
        uuidv4 = str(uuid.uuid4())

        pelicula = {
            "tenant_id": tenant_id,
            "uuid": uuidv4,
            "pelicula_datos": pelicula_datos
        }

        dynamodb = boto2.resource("dynamodb")
        table = dynamodb.Table(nombre_tabla)
        response = table.put_item(Item=pelicula)

        # ============================
        # 4) LOG DE ÉXITO
        # ============================
        log_out = {
            "tipo": "INFO",
            "log_datos": {
                "mensaje": "Película creada exitosamente",
                "tenant_id": tenant_id,
                "uuid": uuidv4,
                "pelicula_datos": pelicula_datos,
                "table_response": response,
                "timestamp": datetime.utcnow().isoformat() + "Z"
            }
        }
        print(json.dumps(log_out, ensure_ascii=False, separators=(',', ':')))

        # ============================
        # 5) RESPUESTA
        # ============================
        return {
            "statusCode": 200,
            "body": json.dumps({
                "ok": True,
                "pelicula": pelicula,
                "response": response
            })
        }

    except Exception as e:
        # ============================
        # 6) LOG DE ERROR
        # ============================
        error_log = {
            "tipo": "ERROR",
            "log_datos": {
                "mensaje": str(e),
                "stack_trace": traceback.format_exc(),
                "event": event,
                "timestamp": datetime.utcnow().isoformat() + "Z"
            }
        }
        print(json.dumps(error_log, ensure_ascii=False, separators=(',', ':')))

        # ============================
        # 7) RESPUESTA DE ERROR
        # ============================
        return {
            "statusCode": 500,
            "body": json.dumps({
                "ok": False,
                "error": str(e)
            })
        }

import json


def obtener_correlativo_por_rut(conn, rut_sin_dv):
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT correlativo_h, nombre, apellido, dv
            FROM master_correlativos
            WHERE rut_sin_dv = %s
            """,
            (rut_sin_dv,)
        )
        return cur.fetchone()


def obtener_ultimo_numero_con_bloqueo(conn):
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT ultimo_numero
            FROM control_folios
            WHERE tipo_folio = 'H'
            FOR UPDATE
            """
        )
        return cur.fetchone()


def insertar_correlativo(conn, nombre, apellido, rut_sin_dv, dv, correlativo_h, usuario):
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO master_correlativos (
                nombre,
                apellido,
                rut_sin_dv,
                dv,
                correlativo_h,
                created_by,
                updated_by
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (
                nombre,
                apellido,
                rut_sin_dv,
                dv,
                correlativo_h,
                usuario,
                usuario
            )
        )


def actualizar_control_folio(conn, nuevo_numero, usuario):
    with conn.cursor() as cur:
        cur.execute(
            """
            UPDATE control_folios
            SET ultimo_numero = %s,
                updated_at = CURRENT_TIMESTAMP,
                updated_by = %s
            WHERE tipo_folio = 'H'
            """,
            (
                nuevo_numero,
                usuario
            )
        )


def registrar_error(conn, payload, mensaje_error, detalle_error=None, correlativo_h_intentado=None, usuario="cloud_function", origen="correlativo"):
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO log_errores_correlativos (
                correlativo_h_intentado,
                rut_sin_dv,
                dv,
                mensaje_error,
                usuario,
                payload_recibido,
                origen,
                detalle_error
            )
            VALUES (%s, %s, %s, %s, %s, %s::jsonb, %s, %s)
            """,
            (
                correlativo_h_intentado,
                payload.get("rut_sin_dv"),
                payload.get("dv"),
                mensaje_error,
                usuario,
                json.dumps(payload),
                origen,
                detalle_error
            )
        )

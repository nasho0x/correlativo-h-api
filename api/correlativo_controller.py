from services.correlativo_service import procesar_correlativo


def correlativo_controller(request):
    if request.method != "POST":
        return {"cod": 405, "desc": "Método no permitido"}, 405

    return procesar_correlativo(request)

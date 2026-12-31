from django.conf import settings
from django.http import HttpResponse
from django.urls import path
from rest_framework.decorators import api_view
from rest_framework.response import Response
from analysis import ca

def model():
    df, dropped = ca.load(settings.DATASET)
    return ca.analyse(ca.contingency(df)), dropped

def index(request):
    return HttpResponse((settings.BASE_DIR / "frontend" / "index.html").read_text(encoding="utf-8"))

@api_view(["GET"])
def analysis(request):
    res, dropped = model()
    return Response({**ca.jsonable(res), "dropped_rows": dropped})

@api_view(["POST"])
def projection(request):
    body = request.data if isinstance(request.data, dict) else {}
    try:
        out = ca.project(model()[0], body.get("type"), body.get("counts"))
    except ValueError as e:
        return Response({"error": str(e)}, status=400)
    return Response(ca.jsonable(out))

urlpatterns = [path("", index), path("api/analysis/", analysis), path("api/project/", projection)]

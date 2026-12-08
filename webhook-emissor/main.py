
import httpx

from fastapi import FastAPI, Request, HTTPException
from starlette.responses import HTMLResponse
from starlette.templating import Jinja2Templates

app = FastAPI()
templates = Jinja2Templates(directory="templates")

SLACK_WEBHOOK_URL = "https://hooks.slack.com/services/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"


@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    return templates.TemplateResponse(
        request,
        "send_item.html"
    )


@app.post("/")
async def send_notification(request: Request):

    form = await request.form()

    titulo = form["title"]
    assunto = form["subject"]
    mensagem = form["message"]

    payload = {
        "text": (
            f"*{titulo}*\n"
            f"*Assunto:* {assunto}\n\n"
            f"{mensagem}"
        )
    }

    try:
        async with httpx.AsyncClient() as client:

            response = await client.post(
                SLACK_WEBHOOK_URL,
                json=payload
            )

        if response.status_code != 200:
            raise HTTPException(
                status_code=502,
                detail="Erro ao enviar notificação para o Slack."
            )

    except httpx.RequestError:
        raise HTTPException(
            status_code=502,
            detail="Não foi possível conectar ao Slack."
        )

    return templates.TemplateResponse(
        request,
        "send_item.html",
        {
            "success": "Notificação enviada com sucesso!",
            "title": titulo,
            "subject": assunto,
            "message": mensagem
        }
    )

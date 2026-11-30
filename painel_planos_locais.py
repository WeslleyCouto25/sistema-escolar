"""Painel administrativo de planos: JSON local ou rascunho opcional por IA."""
import json
import secrets
import hmac
from types import SimpleNamespace
from flask import request, session, redirect, render_template
from gerar_plano_local import validar, processar, norm

def registrar_painel_planos(app, servico):
    @app.route("/mew/plano-local", methods=["GET","POST"])
    def painel_plano_local():
        if not session.get("mew_admin"):
            return redirect("/mew/login")
        if not session.get("plano_local_csrf"):
            session["plano_local_csrf"]=secrets.token_urlsafe(32)
        token=session["plano_local_csrf"]
        vals={"disciplina":"","carga":"","docente_nome":"","docente_titulo":"","modalidade":"EaD","pre_requisitos":"Nenhum","nucleo":"","unidades":"8","ementa_base":"","json_texto":"","origem":"json"}
        erro=None
        resultado=None
        aviso=None
        if request.method=="POST":
            if not hmac.compare_digest(str(request.form.get("csrf","")),token):
                return "Requisição inválida. Recarregue a página.",403
            vals.update({k:request.form.get(k,vals[k]) for k in vals})
            try:
                action=request.form.get("acao")
                if action=="ia":
                    nome=vals["disciplina"].strip()
                    carga=int(vals["carga"])
                    unidades=int(vals["unidades"])
                    if not nome or not vals["ementa_base"].strip() or not vals["nucleo"].strip() or not 1<=unidades<=12 or carga<=0:
                        raise ValueError("Informe disciplina, carga, núcleo, ementa e quantidade de unidades.")
                    from api_planos import consultar_openai_para_plano
                    p=consultar_openai_para_plano({"disciplina":nome,"ementa":vals["ementa_base"],"carga_horaria":f"{carga} horas","numero_unidades":unidades})
                    p["enquadramento_curricular"]=vals["nucleo"]
                    p["pre_requisitos"]=vals["pre_requisitos"]
                    p["modalidade"]=vals["modalidade"]
                    data={"disciplina":nome,"campos_plano":p}
                    validar(data)
                    vals["json_texto"]=json.dumps(data,ensure_ascii=False,indent=2)
                    vals["origem"]="ia"
                    aviso="Rascunho criado pela IA. Confira conteúdo, referências e dados acadêmicos antes de publicar. Nenhum documento emitido."
                elif action=="publicar":
                    if request.form.get("autorizado")!="1":
                        raise ValueError("Confirme a aprovação curricular e autorização de publicação.")
                    if len(vals["json_texto"])>200000:
                        raise ValueError("JSON acima de 200 KB.")
                    data=json.loads(vals["json_texto"])
                    if not isinstance(data,dict):
                        raise ValueError("O JSON deve conter um objeto.")
                    nome=str(data.get("disciplina","")).strip()
                    if vals["disciplina"].strip() and norm(nome)!=norm(vals["disciplina"]):
                        raise ValueError("O nome da disciplina não corresponde ao JSON.")
                    p=data["campos_plano"]
                    if vals["nucleo"].strip():
                        p["enquadramento_curricular"]=vals["nucleo"].strip()
                    nome,campos=validar(data)
                    if int(vals["unidades"])!=campos["numero_unidades"]:
                        raise ValueError("A quantidade de unidades do formulário deve coincidir com o JSON.")
                    carga=int(vals["carga"])
                    if carga<=0 or not vals["docente_nome"].strip() or not vals["docente_titulo"].strip():
                        raise ValueError("Informe carga horária positiva, nome e titulação reais do docente.")
                    if vals["modalidade"] not in ("EaD","Híbrido","Presencial"):
                        raise ValueError("Modalidade inválida.")
                    args=SimpleNamespace(carga=carga,docente_id=None,docente_nome=vals["docente_nome"],docente_titulo=vals["docente_titulo"],modalidade=vals["modalidade"],pre_requisitos=vals["pre_requisitos"],publicar=True,origem="ia" if vals["origem"]=="ia" else "json")
                    resultado=processar(data,args,servico)
                else:
                    raise ValueError("Ação desconhecida.")
            except (ValueError,KeyError,TypeError) as exc:
                erro=str(exc)
            except Exception:
                app.logger.exception("Falha no painel de planos locais")
                erro="Não foi possível concluir a operação. Confira os logs do Render; nenhuma publicação parcial é confirmada."
        return render_template("mew/plano_local.html",vals=vals,csrf=token,erro=erro,aviso=aviso,resultado=resultado)

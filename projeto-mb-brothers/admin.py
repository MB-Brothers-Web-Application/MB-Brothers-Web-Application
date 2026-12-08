from flask import Blueprint, flash, redirect, render_template, request, url_for

from acesso import somente_admin
from catalogo import MODALIDADES
from dados import excluir_aluno, excluir_turma, ler_alunos, ler_turmas, salvar_aluno, salvar_turma


admin = Blueprint("admin", __name__, url_prefix="/admin")

CAMPOS_ALUNO = [
    {"nome": "nome", "rotulo": "Nome completo", "tipo": "text", "obrigatorio": True},
    {"nome": "nascimento", "rotulo": "Data de nascimento", "tipo": "date", "obrigatorio": True},
    {"nome": "telefone", "rotulo": "Telefone", "tipo": "tel", "obrigatorio": True},
    {"nome": "email", "rotulo": "E-mail", "tipo": "email", "obrigatorio": True},
    {"nome": "modalidade", "rotulo": "Modalidade confirmada pela secretaria", "tipo": "select",
     "opcoes": {"": "Sem modalidade", **MODALIDADES}},
    {"nome": "responsavel_nome", "rotulo": "Nome do responsável (menores de 18 anos)", "tipo": "text"},
    {"nome": "responsavel_telefone", "rotulo": "Telefone do responsável", "tipo": "tel"},
    {"nome": "responsavel_vinculo", "rotulo": "Vínculo com o responsável", "tipo": "text"},
    {"nome": "responsavel_autorizacao", "rotulo": "Autorização do responsável confirmada", "tipo": "select",
     "opcoes": {"": "Não / não se aplica", "sim": "Sim"}},
]
SENHA_INICIAL = {"nome": "senha", "rotulo": "Senha inicial para acesso (opcional)", "tipo": "password",
                 "ajuda": "Sem senha, o aluno é cadastrado sem acesso ao portal."}
CAMPOS_TURMA = [
    {"nome": "nome", "rotulo": "Nome da turma", "tipo": "text", "obrigatorio": True},
    {"nome": "modalidade", "rotulo": "Modalidade", "tipo": "select",
     "opcoes": MODALIDADES, "obrigatorio": True},
    {"nome": "dias", "rotulo": "Dias da semana", "tipo": "text", "obrigatorio": True},
    {"nome": "horario", "rotulo": "Horário", "tipo": "text", "obrigatorio": True},
    {"nome": "instrutor", "rotulo": "Instrutor", "tipo": "text", "obrigatorio": True},
    {"nome": "nivel", "rotulo": "Faixa etária ou nível", "tipo": "text", "obrigatorio": True},
    {"nome": "ativa", "rotulo": "Situação", "tipo": "select",
     "opcoes": {"sim": "Ativa", "nao": "Inativa"}, "obrigatorio": True},
]


def procurar_registro(ler, registro_id):
    for registro in ler():
        if str(registro.get("id")) == registro_id:
            return registro
    return None


def carregar_lista(ler, registros):
    modalidade = request.args.get("modalidade", "").strip()
    if modalidade and modalidade not in MODALIDADES:
        return [], "", "Selecione uma modalidade disponível."
    try:
        todos = ler()
    except OSError:
        return [], modalidade, f"Não foi possível carregar {registros} agora."
    if modalidade:
        todos = [registro for registro in todos if registro.get("modalidade") == modalidade]
    return todos, modalidade, ""


def formulario(titulo, campos, voltar, salvar, ler=None, registro_id=None, valores=None):
    erro = ""
    valores = valores or {}
    if registro_id is not None:
        try:
            valores = procurar_registro(ler, registro_id)
        except OSError:
            flash("Não foi possível carregar o cadastro agora.", "erro")
            return redirect(voltar)
        if valores is None:
            flash("Cadastro não encontrado.", "erro")
            return redirect(voltar)

    if request.method == "POST":
        enviados = {campo["nome"]: request.form.get(campo["nome"], "") for campo in campos}
        try:
            salvar(enviados, registro_id)
        except ValueError as falha:
            erro = str(falha)
        except KeyError:
            flash("Cadastro não encontrado.", "erro")
            return redirect(voltar)
        except OSError:
            erro = "Não foi possível salvar as alterações agora."
        else:
            flash("Cadastro salvo com sucesso.", "sucesso")
            return redirect(voltar)
        enviados.pop("senha", None)
        valores = enviados

    return render_template("admin/formulario.html", titulo=titulo, campos=campos,
                           valores=valores, erro=erro, voltar_url=voltar)


def confirmar(titulo, descricao, volto, ler, excluir, registro_id, mensagem):
    try:
        registro = procurar_registro(ler, registro_id)
    except OSError:
        flash("Não foi possível carregar o cadastro agora.", "erro")
        return redirect(volto)
    if registro is None:
        flash("Cadastro não encontrado.", "erro")
        return redirect(volto)

    erro = ""
    if request.method == "POST":
        try:
            removeu = excluir(registro_id)
        except ValueError as falha:
            erro = str(falha)
        except KeyError:
            flash("Cadastro não encontrado.", "erro")
            return redirect(volto)
        except OSError:
            erro = "Não foi possível concluir a operação agora."
        else:
            flash(mensagem if removeu else "Cadastro não encontrado.",
                  "sucesso" if removeu else "erro")
            return redirect(volto)
    return render_template("admin/confirmar.html", titulo=titulo, acao=titulo,
                           descricao=descricao, nome=registro["nome"], erro=erro, voltar_url=volto)


@admin.route("", strict_slashes=False)
@somente_admin
def painel():
    links = [
        {"titulo": "Alunos", "descricao": "Cadastre, consulte e atualize os dados dos alunos.",
         "url": url_for("admin.alunos")},
        {"titulo": "Turmas", "descricao": "Organize turmas, modalidades e horários da academia.",
         "url": url_for("admin.turmas")},
    ]
    return render_template("admin/painel.html", links=links)


@admin.route("/alunos")
@somente_admin
def alunos():
    registros, modalidade, erro = carregar_lista(ler_alunos, "os alunos")
    itens = []
    for aluno in registros:
        itens.append({
            "celulas": [aluno["nome"], aluno["nascimento"], aluno["telefone"], aluno["email"],
                        MODALIDADES.get(aluno.get("modalidade"), "Sem modalidade")],
            "editar_url": url_for("admin.editar_aluno", registro_id=aluno["id"]),
            "excluir_url": url_for("admin.excluir_aluno_view", registro_id=aluno["id"]),
        })
    return render_template("admin/lista.html", titulo="Alunos", colunas=[
        "Nome", "Nascimento", "Telefone", "E-mail", "Modalidade",
    ], itens=itens, novo_url=url_for("admin.novo_aluno"), novo_rotulo="Cadastrar aluno",
        modalidades=MODALIDADES, modalidade_selecionada=modalidade,
        erro=erro, vazio="Nenhum aluno encontrado.", rotulo_excluir="Excluir")


@admin.route("/alunos/novo", methods=["GET", "POST"])
@somente_admin
def novo_aluno():
    return formulario("Cadastrar aluno", CAMPOS_ALUNO + [SENHA_INICIAL],
                      url_for("admin.alunos"), salvar_aluno)


@admin.route("/alunos/<registro_id>/editar", methods=["GET", "POST"])
@somente_admin
def editar_aluno(registro_id):
    senha_nova = {**SENHA_INICIAL, "rotulo": "Nova senha (opcional)",
                  "ajuda": "Deixe em branco para manter o acesso atual."}
    return formulario("Editar aluno", CAMPOS_ALUNO + [senha_nova], url_for("admin.alunos"),
                      salvar_aluno, ler_alunos, registro_id)


@admin.route("/alunos/<registro_id>/excluir", methods=["GET", "POST"])
@somente_admin
def excluir_aluno_view(registro_id):
    return confirmar("Excluir aluno", "O cadastro e o acesso ao portal serão removidos.",
                     url_for("admin.alunos"), ler_alunos, excluir_aluno, registro_id,
                     "Aluno excluído com sucesso.")


@admin.route("/turmas")
@somente_admin
def turmas():
    registros, modalidade, erro = carregar_lista(ler_turmas, "as turmas")
    itens = []
    for turma in registros:
        ativa = turma.get("ativa") == "sim"
        itens.append({
            "celulas": [turma["nome"], MODALIDADES.get(turma.get("modalidade"), turma.get("modalidade")),
                        turma["dias"], turma["horario"], turma["instrutor"] or "A confirmar",
                        turma["nivel"] or "A confirmar", "Ativa" if ativa else "Inativa"],
            "editar_url": url_for("admin.editar_turma", registro_id=turma["id"]),
            "excluir_url": url_for("admin.excluir_turma_view", registro_id=turma["id"]) if ativa else None,
        })
    return render_template("admin/lista.html", titulo="Turmas", colunas=[
        "Nome", "Modalidade", "Dias", "Horário", "Instrutor", "Faixa etária ou nível", "Situação",
    ], itens=itens, novo_url=url_for("admin.nova_turma"), novo_rotulo="Cadastrar turma",
        modalidades=MODALIDADES, modalidade_selecionada=modalidade,
        erro=erro, vazio="Nenhuma turma encontrada.", rotulo_excluir="Desativar")


@admin.route("/turmas/nova", methods=["GET", "POST"])
@somente_admin
def nova_turma():
    return formulario("Cadastrar turma", CAMPOS_TURMA, url_for("admin.turmas"),
                      salvar_turma, valores={"ativa": "sim"})


@admin.route("/turmas/<registro_id>/editar", methods=["GET", "POST"])
@somente_admin
def editar_turma(registro_id):
    return formulario("Editar turma", CAMPOS_TURMA, url_for("admin.turmas"),
                      salvar_turma, ler_turmas, registro_id)


@admin.route("/turmas/<registro_id>/excluir", methods=["GET", "POST"])
@somente_admin
def excluir_turma_view(registro_id):
    return confirmar("Desativar turma", "A turma fica no painel, mas deixa de aparecer na página pública.",
                     url_for("admin.turmas"), ler_turmas, excluir_turma, registro_id,
                     "Turma desativada com sucesso.")

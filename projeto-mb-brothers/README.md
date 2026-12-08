# MB Brothers: páginas públicas

Dentro de `projeto-mb-brothers`, instale os requisitos e execute `python main.py`:

```sh
python -m pip install -r requirements.txt
python main.py
```

A aplicação abre em `http://127.0.0.1:5000`. As páginas públicas incluem
`/planos` e `/turmas`; o endereço antigo `/servicos` redireciona para `/planos`.

- **Planos:** o arquivo `data/planos.csv` só tem cabeçalho até a academia
  fornecer nomes, valores e condições. Colunas: `nome,descricao,valor`.
- **Turmas:** `data/turmas.csv` usa os horários já presentes no site. Só
  registros com `ativa=sim` aparecem e campos de instrutor e nível ainda
  sem confirmação são mostrados como “A confirmar”. O filtro usa GET,
  por exemplo `/turmas?modalidade=boxe`. Cada modalidade aparece em um card,
  que reúne os horários das turmas ativas.

## Acesso, alunos e administração

- `/login`: o mesmo formulário para alunos e administradores.
- `/cadastro`: cria uma conta de aluno. Menores precisam dos dados e da
  autorização de um responsável. Cadastro no portal não efetiva matrícula.
- `/meu-cadastro`: o aluno pode consultar os próprios dados e editar telefone
  e e-mail. `/matricula` abre o WhatsApp da secretaria, sem registrar uma
  matrícula automática.
- `/admin`: painel protegido. Permite cadastrar, listar, editar e excluir
  alunos; cadastrar, listar, editar e desativar turmas; e filtrar listas por
  modalidade. Turmas desativadas continuam no painel e somem do site público.

Os Blueprints ficam em `admin.py` (painel) e `perfil.py` (área do aluno).
O login compartilhado e as páginas públicas ficam em `routes.py`.

### Contas e arquivos locais

O Flask cria `data/privado/` ao iniciar. Os arquivos de alunos, usuários,
turmas editáveis e a chave de sessão ficam nesse diretório, fora do Git.
Os arquivos `*.exemplo.csv` do repositório mostram apenas os cabeçalhos.
A grade pública inicial vem de `data/turmas.csv`; depois de inicializar, a
versão usada pelo site e pelo painel é a cópia privada.

Para adicionar um administrador, execute na pasta do Flask:

```sh
python criar_admin.py
```

O comando pergunta o e-mail e a senha e nunca grava a senha em texto puro.
Se você já recebeu um `usuarios.csv` preparado, pode colocá-lo em
`data/privado/usuarios.csv` **numa instalação nova**. Não sobrescreva um CSV
que já tem contas. Para escolher outro diretório, defina `MB_DATA_DIR`.

Use dados fictícios no teste. Troque senhas de demonstração antes de
qualquer publicação, forneça uma chave própria em `MB_SECRET_KEY` e use
`MB_COOKIE_SECURE=1` quando o serviço estiver em HTTPS. A persistência em CSV
é adequada para a demonstração local com uma instância do Flask.

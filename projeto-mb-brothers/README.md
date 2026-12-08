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

# 🏛️ Demanda Cidadã

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Licença](https://img.shields.io/badge/licen%C3%A7a-MIT-green)
![Dependências](https://img.shields.io/badge/depend%C3%AAncias-zero%20(s%C3%B3%20biblioteca%20padr%C3%A3o)-blue)
![Status](https://img.shields.io/badge/status-v0.1.0%20funcional-orange)

**A ponte entre o cidadão e o gabinete.** O morador registra o problema do
bairro, recebe um número de protocolo e o gabinete acompanha, encaminha e
presta contas — com relatório por bairro e tema.

> **EN:** *Demanda Cidadã* ("Citizen Demand") is a zero-dependency Python CLI
> that bridges citizens and a parliamentary office: residents report
> neighborhood issues (lighting, potholes, trash, water, health, transport),
> get a tracking protocol number, and the office filters, updates status with
> full history, and reports open demands and average resolution time by
> neighborhood and theme. Local JSON storage, optional name, no ID numbers.

## O problema

Quem trabalha em gabinete parlamentar conhece a cena: o pedido chega por
WhatsApp, ligação, bilhete e conversa na rua. Sem registro, a demanda se
perde, o cidadão não tem como acompanhar, o assessor não sabe o que já foi
encaminhado e ninguém consegue responder "quais bairros mais pedem o quê?".

O **Demanda Cidadã** resolve isso com o mínimo viável e honesto:

- 📝 **Registro simples** — categoria, bairro, descrição e urgência.
- 🔢 **Protocolo automático** — ex.: `DC-2026-000001`, para o cidadão acompanhar.
- 🔎 **Filtros do gabinete** — por bairro, tema, status e urgência.
- 🔄 **Status com histórico** — recebida → em análise → encaminhada → resolvida,
  cada mudança registrada com data e observação.
- 📊 **Relatório** — demandas por bairro e tema, abertas e tempo médio de resolução.
- 🔒 **Privacidade por padrão** — nome opcional, **sem CPF** nem documento,
  dados em arquivo JSON local. Nada sai da máquina.

Categorias: `iluminacao`, `buraco`, `lixo`, `agua`, `saude`, `transporte`, `outro`.
Urgências: `baixa`, `media`, `alta`, `critica`. Acentos são aceitos
(`iluminação`, `média`, `em análise` funcionam).

## Instalação

Requer apenas **Python 3.10+** — nenhuma dependência externa.

```bash
git clone https://github.com/jadsonalvespe/demanda-cidada.git
cd demanda-cidada
python3 -m demanda_cidada --help
```

## Uso

Os dados ficam em `demandas.json` (use `--arquivo outro.json` para trocar).

### Registrar uma demanda

```bash
python3 -m demanda_cidada nova \
  --categoria iluminacao --bairro Centro \
  --descricao "Poste apagado na esquina da praça há três noites." \
  --urgencia alta
```

Saída real:

```text
Demanda registrada com sucesso!
Protocolo: DC-2026-000001
Categoria: Iluminação | Bairro: Centro | Urgência: Alta | Status: Recebida
Guarde o número do protocolo para acompanhar o andamento.
```

### Listar e filtrar (visão do gabinete)

```bash
python3 -m demanda_cidada --arquivo examples/demandas-exemplo.json listar --bairro Jatobá
```

```text
2 demanda(s) encontrada(s):

DC-2026-000003  [Crítica]  Lixo / limpeza    Jatobá                Recebida      [EXEMPLO FICTÍCIO] Entulho acumulado na esquina da escola do bairro.
DC-2026-000002  [  Média]  Buraco / via      Jatobá                Resolvida     [EXEMPLO FICTÍCIO] Buraco grande em frente ao ponto de ônibus.
```

Filtros combináveis: `--bairro`, `--categoria` (ou `--tema`), `--status`, `--urgencia`.
A lista vem ordenada da maior para a menor urgência.

### Atualizar status e ver o histórico

```bash
python3 -m demanda_cidada status DC-2026-000001 encaminhada --observacao "Ofício enviado ao órgão responsável."
python3 -m demanda_cidada mostrar DC-2026-000001
```

### Relatório por bairro e tema

```bash
python3 -m demanda_cidada --arquivo examples/demandas-exemplo.json relatorio
```

```text
RELATÓRIO DE DEMANDAS
========================================
Total: 3 | Abertas: 2 | Resolvidas: 1
Tempo médio de resolução: 48.0 h

Por bairro:
  Jatobá: 2 (abertas: 1)
  Centro: 1 (abertas: 1)

Por tema:
  Iluminação: 1
  Buraco / via: 1
  Lixo / limpeza: 1

Por status:
  Encaminhada: 1
  Resolvida: 1
  Recebida: 1
```

> Os dados de `examples/` são **fictícios**, só para demonstração.

## Estrutura

```text
demanda-cidada/
├── demanda_cidada/
│   ├── __init__.py
│   ├── __main__.py
│   ├── core.py        # regras: protocolo, filtros, status, relatório
│   └── cli.py         # comandos nova / listar / mostrar / status / relatorio
├── examples/          # dados fictícios de demonstração
├── tests/             # unittest (biblioteca padrão)
├── pyproject.toml
├── LICENSE            # MIT
└── README.md
```

## Testes

```bash
python3 -m unittest discover -s tests -v
```

## Roadmap

- [ ] Exportar relatório em CSV/PDF para prestação de contas
- [ ] Formulário web simples (sem cadastro, só protocolo)
- [ ] Aviso ao cidadão na mudança de status (e-mail/WhatsApp, com consentimento)
- [ ] Mapa de demandas por bairro
- [ ] Importação de demandas vindas de planilha do gabinete

## Contribuição

Contribuições são bem-vindas — especialmente de quem trabalha em gabinete ou
em associação de bairro e sabe onde o calo aperta.

1. Faça um fork e crie uma branch (`git checkout -b minha-melhoria`).
2. Mantenha **zero dependências**: só biblioteca padrão do Python.
3. Rode os testes e adicione testes para o que mudar.
4. Nunca commite dados reais de cidadãos — `demandas.json` já está no `.gitignore`.
5. Abra um Pull Request descrevendo o problema que sua mudança resolve.

## Autor

**Jadson Alves** ([@jadsonalvespe](https://github.com/jadsonalvespe)) —
assessor parlamentar em Petrolina/PE.

## Licença

[MIT](LICENSE) © 2026 Jadson Alves. Use, adapte para o seu gabinete ou
município e compartilhe de volta.

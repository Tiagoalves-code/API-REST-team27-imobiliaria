# API Imobiliária - Grupo 27

**Tema:** Imobiliária
**Integrantes do Grupo:**
- Raul Felipe Rego Souza
- Tiago Alves Pereira
- Marcus Vinícius da Silva Lima
- Italo Francisco Almeida de Oliveira 
- Kaila Beatriz Silva de Moura

## Descrição do Problema

As empresas do setor imobiliário precisam focar na documentação e no acompanhamento dos imóveis que estão à venda ou para alugar, evitando o emprego de métodos manuais, que são suscetíveis a falhas no status e dados desatualizados. Esta API REST resolve esse problema ao oferecer funcionalidades completas para registrar, buscar, filtrar, modificar e concluir operações imobiliárias, além de fornecer um resumo rápido da carteira conforme o status.

## Tecnologias Utilizadas

- Python 3
- Django 6.1 & Django REST Framework (DRF)
- MySQL 8.4 (banco principal via Docker Compose)
- SQLite em memória (execução isolada dos testes automatizados)
- Python-dotenv (gerenciamento de variáveis de ambiente)

## Estrutura do Projeto
```text
API-REST-team27-imobiliaria/
├── config/                 # Configurações gerais do Django, conexão MySQL e rotas raiz (/api/ e /admin/)
├── imoveis/                # App principal (models, serializers, views, admin, urls, tests e migrations)
├── postman/                # Coleção exportada de testes da API
├── .gitignore              # Arquivos ignorados pelo Git (.venv, .env, db.sqlite3, etc.)
├── docker-compose.yml      # Orquestração do container MySQL 8.4
├── manage.py               # Utilitário de linha de comando do Django
├── relatorio_modelagem.py  # Script auxiliar de resumo das entidades e relacionamentos
├── requirements.txt        # Dependências do projeto
└── README.md               # Documentação do projeto
```

## Modelagem e Regras de Negócio

O sistema foi modelado com **4 entidades relacionais** no app `imoveis` (`imoveis/models.py`):

### 1. Bairro
Armazena as localidades onde os imóveis estão situados.

| Campo | Tipo | Obrigatoriedade / Padrão | Descrição |
| :--- | :--- | :--- | :--- |
| `id` | `BigAutoField` | Automático | Identificador único |
| `nome` | `CharField(100)` | Obrigatório (único) | Nome do bairro |
| `cidade` | `CharField(100)` | Obrigatório | Município do bairro |
| `zona` | `CharField(50)` | Obrigatório | Região/zona da cidade |
| `ativo` | `BooleanField` | Padrão: `True` | Indica se o bairro está ativo para novos cadastros |

### 2. Corretor
Cadastro dos profissionais responsáveis pelo acompanhamento das visitas.

| Campo | Tipo | Obrigatoriedade / Padrão | Descrição |
| :--- | :--- | :--- | :--- |
| `id` | `BigAutoField` | Automático | Identificador único |
| `nome` | `CharField(150)` | Obrigatório | Nome completo do corretor |
| `creci` | `CharField(30)` | Obrigatório (único) | Registro profissional no conselho |
| `telefone` | `CharField(20)` | Obrigatório | Telefone de contato |
| `comissao_percentual` | `DecimalField(5, 2)` | Obrigatório | Percentual de comissão do corretor |
| `ativo` | `BooleanField` | Padrão: `True` | Indica se o corretor está ativo |

### 3. Imóvel (Recurso principal da API REST)
Entidade central exposta nos endpoints `/api/imoveis/`.

| Campo | Tipo | Obrigatoriedade / Padrão | Descrição e Opções |
| :--- | :--- | :--- | :--- |
| `id` | `BigAutoField` | Automático (somente leitura) | Identificador único do imóvel |
| `bairro` | `ForeignKey(Bairro)` | Obrigatório (`on_delete=PROTECT`) | ID do bairro onde o imóvel está localizado |
| `titulo` | `CharField(150)` | Obrigatório | Título descritivo do anúncio |
| `tipo` | `CharField(20)` | Obrigatório | Categoria: `casa`, `apartamento` ou `terreno` |
| `finalidade` | `CharField(20)` | Obrigatório | Modalidade: `venda` ou `aluguel` |
| `preco` | `DecimalField(12, 2)` | Obrigatório (`> 0`) | Valor de venda ou locação em reais |
| `quartos` | `IntegerField` | Obrigatório (`>= 0`) | Quantidade de dormitórios (`0` permitido para terrenos) |
| `area_m2` | `DecimalField(10, 2)` | Obrigatório (`> 0`) | Área total em metros quadrados |
| `status` | `CharField(20)` | Padrão: `disponivel` | Situação atual: `disponivel`, `negociando` ou `fechado` |
| `criado_em` | `DateTimeField` | Automático (somente leitura) | Data e hora de cadastro do registro |

### 4. Visita
Registra o histórico de visitas e propostas realizadas nos imóveis.

| Campo | Tipo | Obrigatoriedade / Padrão | Descrição e Opções |
| :--- | :--- | :--- | :--- |
| `id` | `BigAutoField` | Automático | Identificador único |
| `imovel` | `ForeignKey(Imovel)` | Obrigatório (`on_delete=CASCADE`) | Imóvel visitado |
| `corretor` | `ForeignKey(Corretor)` | Obrigatório (`on_delete=PROTECT`) | Corretor responsável pela visita |
| `codigo_visita` | `CharField(30)` | Obrigatório (único) | Código identificador do agendamento |
| `nome_cliente` | `CharField(150)` | Obrigatório | Nome do cliente interessado |
| `data_visita` | `DateField` | Obrigatório | Data agendada/realizada da visita |
| `valor_proposta` | `DecimalField(12, 2)` | Opcional (`null=True, blank=True`) | Valor ofertado pelo cliente, se houver |
| `situacao` | `CharField(20)` | Padrão: `agendada` | Status da visita: `agendada`, `realizada` ou `cancelada` |

### Integridade e Ordenação
- **Ordenação padrão (`Meta.ordering`):** Os registros são listados do mais recente para o mais antigo (`-criado_em`, seguido por `id`).
- **Validação em duas camadas:** As regras de domínio (`preco > 0`, `area_m2 > 0` e `quartos >= 0`) são validadas tanto na camada da API (`ImovelSerializer`, retornando `400 Bad Request`) quanto diretamente no banco de dados via `CheckConstraint`.
- **Encerramento de negócio:** A transição para o status `fechado` por meio da ação `/api/imoveis/{id}/fechar_negocio/` é idempotente em proteção — tentativas repetidas em imóveis já fechados retornam `409 Conflict`.

## Diagrama Entidade-Relacionamento (ER)

```mermaid
erDiagram
    BAIRRO ||--o{ IMOVEL : possui
    IMOVEL ||--o{ VISITA : recebe
    CORRETOR ||--o{ VISITA : realiza

    BAIRRO {
        int id PK
        string nome UK
        string cidade
        string zona
        boolean ativo
    }

    IMOVEL {
        int id PK
        int bairro_id FK
        string titulo
        string tipo
        string finalidade
        decimal preco
        int quartos
        decimal area_m2
        string status
        datetime criado_em
    }

    CORRETOR {
        int id PK
        string nome
        string creci UK
        string telefone
        decimal comissao_percentual
        boolean ativo
    }

    VISITA {
        int id PK
        int imovel_id FK
        int corretor_id FK
        string codigo_visita UK
        string nome_cliente
        date data_visita
        decimal valor_proposta
        string situacao
    }
```

## Painel Administrativo (Django Admin)

Todos os modelos estão registrados em `imoveis/admin.py` para gestão interna via `/admin/`:

- **`ImovelAdmin`:** Exibe `id`, `titulo`, `bairro`, `tipo`, `finalidade`, `preco`, `quartos`, `area_m2`, `status` e `criado_em`; filtra por `tipo`, `finalidade`, `status`, `bairro` e `criado_em`; busca por `titulo` e `bairro__nome`.
- **`BairroAdmin`:** Exibe `id`, `nome`, `cidade`, `zona` e `ativo`; filtra por `cidade`, `zona` e `ativo`; busca por `nome` e `cidade`.
- **`CorretorAdmin`:** Exibe `id`, `nome`, `creci`, `telefone`, `comissao_percentual` e `ativo`; filtra por `ativo`; busca por `nome`, `creci` e `telefone`.
- **`VisitaAdmin`:** Exibe `id`, `codigo_visita`, `imovel`, `corretor`, `data_visita` e `situacao`; filtra por `situacao` e `data_visita`; busca por `codigo_visita`, `nome_cliente`, `imovel__titulo` e `corretor__nome`.

## Como Instalar e Rodar

### 1. Clonar o repositório e acessar a pasta

```bash
git clone https://github.com/Tiagoalves-code/API-REST-team27-imobiliaria.git
cd API-REST-team27-imobiliaria
```

### 2. Criar e ativar o ambiente virtual

Windows (PowerShell): 
```powershell
python -m venv .venv 
.\.venv\Scripts\Activate.ps1
```

Windows (CMD):
```dos
python -m venv .venv
.venv\Scripts\activate.bat
```

Linux/macOS:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instalar as dependências
```bash
pip install -r requirements.txt
```

### 4. Configurar variáveis de ambiente (`.env`)
Crie um arquivo `.env` na raiz do projeto (mesmo nível do `manage.py`) com as credenciais do MySQL:
```env
DB_NAME=imobiliaria_db
DB_USER=imobiliaria_user
DB_PASSWORD=imobiliaria_pass
DB_HOST=127.0.0.1
DB_PORT=3306
```

### 5. Subir o banco de dados MySQL via Docker
```bash
docker compose up -d
```

### 6. Aplicar as migrações do banco de dados
```bash
python manage.py migrate
```

### 7. Criar superusuário para acessar o Django Admin
```bash
python manage.py createsuperuser
```

> **Pré-requisito para cadastrar imóveis:** Como o campo `bairro` é obrigatório em `Imovel` e o cadastro de bairros é feito via painel administrativo, acesse `http://127.0.0.1:8000/admin/` após criar o superusuário e cadastre ao menos um **Bairro** antes de realizar requisições `POST` em `/api/imoveis/`.

### 8. Iniciar o servidor local
```bash
python manage.py runserver
```

Obs: A API ficará disponível em `http://127.0.0.1:8000/api/` e o painel administrativo em `http://127.0.0.1:8000/admin/`.

## Endpoints da API

> **Nota:** Os recursos auxiliares (`Bairro`, `Corretor` e `Visita`) são gerenciados diretamente pelo **Django Admin**, enquanto a API REST expõe o ciclo completo do recurso principal **`Imovel`**.

| Verbo | Rota | Descrição | Status de Sucesso |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/imoveis/` | Lista os imóveis; aceita filtros `?tipo=`, `?finalidade=`, `?quartos_min=` e `?bairro=` | `200 OK` |
| `POST` | `/api/imoveis/` | Cadastra um novo imóvel | `201 Created` |
| `GET` | `/api/imoveis/{id}/` | Detalha um imóvel específico pelo ID | `200 OK` |
| `PUT` | `/api/imoveis/{id}/` | Substitui todos os dados editáveis de um imóvel | `200 OK` |
| `PATCH` | `/api/imoveis/{id}/` | Atualiza parcialmente um ou mais campos de um imóvel | `200 OK` |
| `DELETE` | `/api/imoveis/{id}/` | Remove um imóvel do cadastro | `204 No Content` |
| `POST` | `/api/imoveis/{id}/fechar_negocio/` | Altera o status do imóvel para `fechado` (retorna `409` se já estiver fechado) | `200 OK` |
| `GET` | `/api/imoveis/resumo/` | Retorna o total de imóveis e a contagem agrupada por status | `200 OK` |

### Códigos de Erro Tratados
- **`400 Bad Request`:** Dados inválidos ou violação das regras de validação (`preco <= 0`, `area_m2 <= 0`, `quartos < 0`, `bairro` inexistente ou opções fora de `choices`).
- **`404 Not Found`:** Imóvel não encontrado para o `{id}` informado.
- **`405 Method Not Allowed`:** Verbo HTTP não suportado na rota solicitada.
- **`409 Conflict`:** Tentativa de executar `fechar_negocio` em um imóvel cujo status já é `fechado`.

## Exemplos de Requisição e Resposta (JSON)

### 1. Cadastrar imóvel (`POST /api/imoveis/`)
**Requisição:**
```json
{
  "bairro": 1,
  "titulo": "Apartamento Centro",
  "tipo": "apartamento",
  "finalidade": "venda",
  "preco": "450000.00",
  "quartos": 2,
  "area_m2": "68.50"
}
```

**Resposta (201 Created):** 
```json
{
  "id": 1,
  "titulo": "Apartamento Centro",
  "tipo": "apartamento",
  "finalidade": "venda",
  "preco": "450000.00",
  "quartos": 2,
  "area_m2": "68.50",
  "status": "disponivel",
  "criado_em": "2026-12-03T20:30:00-03:00",
  "bairro": 1
}
```

### 2. Listar e Filtrar imóveis (`GET /api/imoveis/?tipo=apartamento&finalidade=venda&quartos_min=2&bairro=1`)
**Requisição: sem corpo (Body vazio).**

**Resposta (200 OK):**
```json
[
  {
    "id": 1,
    "titulo": "Apartamento Centro",
    "tipo": "apartamento",
    "finalidade": "venda",
    "preco": "450000.00",
    "quartos": 2,
    "area_m2": "68.50",
    "status": "disponivel",
    "criado_em": "2026-12-03T20:30:00-03:00",
    "bairro": 1
  }
]
```

### 3. Detalhar um imóvel (`GET /api/imoveis/1/`)
**Requisição: sem corpo (Body vazio).**

**Resposta (200 OK):**
```json
{
  "id": 1,
  "titulo": "Apartamento Centro",
  "tipo": "apartamento",
  "finalidade": "venda",
  "preco": "450000.00",
  "quartos": 2,
  "area_m2": "68.50",
  "status": "disponivel",
  "criado_em": "2026-12-03T20:30:00-03:00",
  "bairro": 1
}
```

### 4. Substituir imóvel completo (`PUT /api/imoveis/1/`)
**Requisição:**
```json
{
  "bairro": 1,
  "titulo": "Apartamento Centro Reformado",
  "tipo": "apartamento",
  "finalidade": "venda",
  "preco": "480000.00",
  "quartos": 3,
  "area_m2": "72.00",
  "status": "disponivel"
}
```

**Resposta (200 OK):**
```json
{
  "id": 1,
  "titulo": "Apartamento Centro Reformado",
  "tipo": "apartamento",
  "finalidade": "venda",
  "preco": "480000.00",
  "quartos": 3,
  "area_m2": "72.00",
  "status": "disponivel",
  "criado_em": "2026-12-03T20:30:00-03:00",
  "bairro": 1
}
```

### 5. Atualizar parcialmente (`PATCH /api/imoveis/1/`)
**Requisição:**
```json
{
  "status": "negociando",
  "preco": "470000.00"
}
```

**Resposta (200 OK):**
```json
{
  "id": 1,
  "titulo": "Apartamento Centro Reformado",
  "tipo": "apartamento",
  "finalidade": "venda",
  "preco": "470000.00",
  "quartos": 3,
  "area_m2": "72.00",
  "status": "negociando",
  "criado_em": "2026-12-03T20:30:00-03:00",
  "bairro": 1
}
```

### 6. Fechar negócio (`POST /api/imoveis/1/fechar_negocio/`)

**Requisição: sem corpo (Body vazio).**

**Resposta na primeira chamada (200 OK):**
```json
{
  "id": 1,
  "titulo": "Apartamento Centro Reformado",
  "tipo": "apartamento",
  "finalidade": "venda",
  "preco": "470000.00",
  "quartos": 3,
  "area_m2": "72.00",
  "status": "fechado",
  "criado_em": "2026-12-03T20:30:00-03:00",
  "bairro": 1
}
```

**Resposta se o imóvel já estiver fechado (409 Conflict):**
```json
{
  "detail": "O imóvel já está fechado."
}
```

### 7. Consultar resumo (`GET /api/imoveis/resumo/`)
**Requisição: sem corpo (Body vazio).**

**Resposta (200 OK):**
```json
{
  "total_imoveis": 4,
  "por_status": {
    "disponivel": 2,
    "negociando": 1,
    "fechado": 1
  }
}
```

### 8. Excluir imóvel (`DELETE /api/imoveis/1/`)

**Requisição: sem corpo (Body vazio).**

**Resposta (204 No Content):** sem corpo na resposta.

## Exemplos de Situações de Erro

### 1. Dados inválidos na validação (`400 Bad Request` — `POST /api/imoveis/`)
Ocorre quando algum campo viola as validações do serializer (por exemplo, `preco` ou `area_m2` menor/igual a `0` ou `quartos` negativo).

**Requisição:**
```json
{
  "bairro": 1,
  "titulo": "Casa Jardim",
  "tipo": "casa",
  "finalidade": "venda",
  "preco": "-10.00",
  "quartos": -1,
  "area_m2": "0.00"
}
``` 

**Resposta (400 Bad Request):**
```json
{
  "preco": [
    "O preço deve ser maior que zero."
  ],
  "quartos": [
    "A quantidade de quartos não pode ser negativa."
  ],
  "area_m2": [
    "A área em m² deve ser maior que zero."
  ]
}
```

### 2. Imóvel inexistente (`404 Not Found` — `GET /api/imoveis/99999/`)
Ocorre ao tentar consultar, atualizar, excluir ou fechar negócio de um `{id}` que não existe na base.

**Requisição: sem corpo (Body vazio) em `/api/imoveis/99999/`.**

**Resposta (404 Not Found):**
```json
{
  "detail": "Não encontrado."
}
```

### 3. Método HTTP não permitido (`405 Method Not Allowed` — `DELETE /api/imoveis/resumo/`)
Ocorre quando um verbo HTTP não aceito pela rota é enviado (por exemplo, `DELETE` na rota auxiliar `/api/imoveis/resumo/`, que aceita apenas `GET`).

**Requisição: sem corpo (Body vazio) com método `DELETE` em `/api/imoveis/resumo/`.**

**Resposta (405 Method Not Allowed):**
```json
{
  "detail": "Método \"DELETE\" não permitido."
}
```

### 4. Negócio já fechado (`409 Conflict` — `POST /api/imoveis/1/fechar_negocio/`)
Ocorre quando `fechar_negocio` é chamado novamente em um imóvel que já está com status `"fechado"`.

**Requisição: sem corpo (Body vazio) em `/api/imoveis/1/fechar_negocio/`.**

**Resposta (409 Conflict):**
```json
{
  "detail": "O imóvel já está fechado."
}
```

## Testes da API (Postman)

Todos os endpoints (`GET`, `POST`, `PUT`, `PATCH`, `DELETE`), filtros por query string, ação `fechar_negocio` (`200` e `409`), rota auxiliar `/api/imoveis/resumo/` e tratamentos de erro (`400`, `404`, `405`) foram validados no **Postman**.

- A coleção de requisições exportada encontra-se na pasta `postman/` deste repositório para importação e execução direta.

## Testes Automatizados

Além da coleção do Postman, o projeto conta com uma suíte de testes automatizados em `imoveis/tests.py` (`APITestCase`), que executa em banco SQLite isolado em memória validando criação, listagem, filtros (`tipo`, `finalidade`, `quartos_min`, `bairro`), atualização parcial, exclusão, ação `fechar_negocio` (`200` e `409`), resumo e erros (`400`, `404`, `405`):

```bash
python manage.py test
```
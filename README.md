# API Imobiliária - Grupo 27

**Tema:** Imobiliaria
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
- Django
- Django REST Framework (DRF)
- SQLite (ambiente de desenvolvimento local)

## Estrutura do Projeto
```
projeto-imobiliaria/
├── config/          # Configurações gerais do Django e rotas raiz (/api/ e /admin/)
├── imoveis/         # App principal com model, serializer,      views, admin e rotas
├── postman/         # Coleção exportada de testes da API
├── .gitignore
├── manage.py
├── requirements.txt
└── README.md
```
## Modelagem e Regras de Negócio

A entidade principal da aplicação é o modelo `Imovel` (`imoveis/models.py`), estruturado com os seguintes campos e restrições:

| Campo | Tipo | Obrigatoriedade / Padrão | Descrição e Opções |
| :--- | :--- | :--- | :--- |
| `id` | `BigAutoField` | Automático (somente leitura) | Identificador único do imóvel |
| `titulo` | `CharField(150)` | Obrigatório | Título descritivo do anúncio |
| `tipo` | `CharField(20)` | Obrigatório | Categoria do imóvel: `casa`, `apartamento` ou `terreno` |
| `finalidade` | `CharField(20)` | Obrigatório | Modalidade do negócio: `venda` ou `aluguel` |
| `preco` | `DecimalField(12, 2)` | Obrigatório (`> 0`) | Valor de venda ou locação em reais |
| `quartos` | `IntegerField` | Obrigatório (`>= 0`) | Quantidade de dormitórios (`0` permitido para terrenos) |
| `area_m2` | `DecimalField(10, 2)` | Obrigatório (`> 0`) | Área total do imóvel em metros quadrados |
| `status` | `CharField(20)` | Padrão: `disponivel` | Situação atual: `disponivel`, `negociando` ou `fechado` |
| `criado_em` | `DateTimeField` | Automático (somente leitura) | Data e hora de cadastro do registro |

### Integridade e Ordenação
- **Ordenação padrão (`Meta.ordering`):** Os registros são listados do mais recente para o mais antigo (`-criado_em`, seguido por `id`).
- **Validação em duas camadas:** As regras de domínio (`preco > 0`, `area_m2 > 0` e `quartos >= 0`) são validadas tanto na camada da API (`ImovelSerializer`, retornando `400 Bad Request`) quanto diretamente no banco de dados via `CheckConstraint`.
- **Encerramento de negócio:** A transição para o status `fechado` por meio da ação `/api/imoveis/{id}/fechar_negocio/` é idempotente em proteção — tentativas repetidas em imóveis já fechados retornam `409 Conflict`.

## Painel Administrativo (Django Admin)

O modelo `Imovel` está registrado em `imoveis/admin.py` (`ImovelAdmin`) para gestão interna via `/admin/`, contando com:
- **Colunas exibidas (`list_display`):** `id`, `titulo`, `tipo`, `finalidade`, `preco`, `quartos`, `area_m2`, `status` e `criado_em`.
- **Filtros laterais (`list_filter`):** Filtragem rápida por `tipo`, `finalidade`, `status` e `criado_em`.
- **Busca textual (`search_fields`):** Pesquisa direta pelo campo `titulo`.

## Como Instalar e Rodar

### 1. Clonar o repositório e acessar a pasta

```bash
git clone https://github.com/Tiagoalves-code/API-REST-team27-imobiliaria.git
cd API-REST-team27-imobiliaria
```

### 2. Criar e ativar o ambiente virtual

Windows(PowerShell): 
```PowerShell
python -m venv venv 
.\venv\Scripts\Activate.ps1
```

Windows(CMD):
```DOS 
python -m venv venv
venv\Scripts\activate.bat
```

Linux/macOS:
```Bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar as dependências
```Bash
pip install -r requirements.txt
```

### 4. Aplicar as migrações do banco de dados
```Bash
python manage.py migrate
```

### 5. (Opcional) Criar superusuário para acessar o Django Admin
```Bash
python manage.py createsuperuser
```

### 6. Iniciar o servidor local
```Bash
python manage.py runserver
```

Obs: A API ficará disponível em http://127.0.0.1:8000/api/ e o painel administrativo em http://127.0.0.1:8000/admin/

## Endpoints da API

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
- **`400 Bad Request`:** Dados inválidos ou violação das regras de validação (`preco <= 0`, `area_m2 <= 0`, `quartos < 0` ou opções fora de `choices`).
- **`404 Not Found`:** Imóvel não encontrado para o `{id}` informado.
- **`405 Method Not Allowed`:** Verbo HTTP não suportado na rota solicitada.
- **`409 Conflict`:** Tentativa de executar `fechar_negocio` em um imóvel cujo status já é `fechado`.

## Exemplos de Requisição e Resposta (JSON)

### 1. Cadastrar imóvel (`POST /api/imoveis/`)
**Requisição:**
```json
{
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
    "criado_em": "2026-12-03T20:30:00-03:00"
}
```

### 2. Listar e Filtrar imóveis (`GET /api/imoveis/?tipo=apartamento&finalidade=venda&quartos_min=2`)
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
    "criado_em": "2026-12-03T20:30:00-03:00"
  }
]
```

### 3. Detalhar um imóvel (GET /api/imoveis/1/)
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
  "criado_em": "2026-12-03T20:30:00-03:00"
}
```

### 4. Substituir imóvel completo (PUT /api/imoveis/1/)
**Requisição:**
```json
{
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
  "criado_em": "2026-12-03T20:30:00-03:00"
}
```

### 5. Atualizar parcialmente (PATCH /api/imoveis/1/)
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
  "criado_em": "2026-12-03T20:30:00-03:00"
}
```

### 6. Fechar negócio (POST /api/imoveis/1/fechar_negocio/)

**Requisição: sem corpo (Body vazio).**

```json
Resposta na primeira chamada (200 OK):

{
  "id": 1,
  "titulo": "Apartamento Centro Reformado",
  "tipo": "apartamento",
  "finalidade": "venda",
  "preco": "470000.00",
  "quartos": 3,
  "area_m2": "72.00",
  "status": "fechado",
  "criado_em": "2026-12-03T20:30:00-03:00"
}
```

**Resposta se o imóvel já estiver fechado (409 Conflict):**
```json
{
  "detail": "O imóvel já está fechado."
}
```

### 7. Consultar resumo (GET /api/imoveis/resumo/)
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

### 8. Excluir imóvel (DELETE /api/imoveis/1/)

Requisição: sem corpo (Body vazio).

Resposta (204 No Content): sem corpo na resposta.

## Exemplos de Situações de Erro

#### 1. Dados inválidos na validação (`400 Bad Request` — `POST /api/imoveis/`)
Ocorre quando algum campo viola as validações do serializer (por exemplo, `preco` ou `area_m2` menor/igual a `0` ou `quartos` negativo).

**Requisição:**
```json
{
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

### 2. Imóvel inexistente (404 Not Found — GET /api/imoveis/99999/)
Ocorre ao tentar consultar, atualizar, excluir ou fechar negócio de um {id} que não existe na base.

**Requisição: sem corpo (Body vazio) em /api/imoveis/99999/.**

**Resposta (404 Not Found):**
```json
{
  "detail": "Não encontrado."
}
```

### 3. Método HTTP não permitido (405 Method Not Allowed — DELETE /api/imoveis/resumo/)
Ocorre quando um verbo HTTP não aceito pela rota é enviado (por exemplo, DELETE na rota auxiliar /api/imoveis/resumo/, que aceita apenas GET).

**Requisição: sem corpo (Body vazio) com método DELETE em /api/imoveis/resumo/.**

**Resposta (405 Method Not Allowed):**
```json
{
  "detail": "Método \"DELETE\" não permitido."
}
```

### 4. Negócio já fechado (409 Conflict — POST /api/imoveis/1/fechar_negocio/)
Ocorre quando fechar_negocio é chamado novamente em um imóvel que já está com status "fechado".

**Requisição: sem corpo (Body vazio) em /api/imoveis/1/fechar_negocio/.**

**Resposta (409 Conflict):**
```json
{
  "detail": "O imóvel já está fechado."
}
```

## Testes da API (Postman)

Todos os endpoints (`GET`, `POST`, `PUT`, `PATCH`, `DELETE`), filtros por query string, ação `fechar_negocio` (`200` e `409`), rota auxiliar `/api/imoveis/resumo/` e tratamentos de erro (`400`, `404`, `405`) foram validados no **Postman**.

- A coleção de requisições exportada encontra-se na pasta `postman/` deste repositório para importação e execução direta.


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

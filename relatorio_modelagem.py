
# Relatório de Modelagem - Sistema Imobiliário

entidades = {
    "Imovel": [
        "titulo",
        "tipo",
        "finalidade",
        "preco",
        "quartos",
        "area_m2",
        "status"
    ],
    "Bairro": [
        "nome",
        "cidade",
        "zona",
        "ativo"
    ],
    "Corretor": [
        "nome",
        "creci",
        "telefone",
        "comissao_percentual",
        "ativo"
    ],
    "Visita": [
        "codigo_visita",
        "nome_cliente",
        "data_visita",
        "valor_proposta",
        "situacao"
    ]
}

print("RELATÓRIO DE MODELAGEM - IMOBILIÁRIA")
print("-" * 45)

for entidade, campos in entidades.items():
    print(f"\nEntidade: {entidade}")
    print("Campos cadastrados:")

    for campo in campos:
        print(f"- {campo}")

print("\nTotal de entidades:", len(entidades))
print("\nRESUMO DE CAMPOS")

for entidade, campos in entidades.items():
    quantidade = len(campos)
    print(f"{entidade}: {quantidade} campos")
    print("\nRELACIONAMENTOS DO SISTEMA")

relacionamentos = [
    "Bairro possui varios imoveis",
    "Imovel possui varias visitas",
    "Corretor acompanha varias visitas"
]

for relacionamento in relacionamentos:
    print("\nRELACIONAMENTOS DO SISTEMA")

relacionamentos = [
    "Bairro possui varios imoveis",
    "Imovel possui varias visitas",
    "Corretor acompanha varias visitas"
]

for relacionamento in relacionamentos:
    print("-", relacionamento)
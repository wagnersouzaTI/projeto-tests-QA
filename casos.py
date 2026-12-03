"""Catálogo dos 10 casos de teste do Grupo 5 (Automation Exercise).

É a FONTE ÚNICA: os testes, o relatório e os slides usam estes mesmos dados,
então a documentação nunca fica diferente do que foi automatizado.
"""

SITE = "https://automationexercise.com"

FLUXOS = {
    1: "Cadastro, login e exclusão",
    2: "Busca de produtos",
    3: "Carrinho",
    4: "Checkout",
    5: "Formulário de contato",
}

CRITERIOS = {
    "CA01": "Cadastro aceita dados válidos e impede e-mail repetido; senha errada não dá acesso",
    "CA02": "Busca mostra produtos relacionados ao termo pesquisado",
    "CA03": "Carrinho mostra itens, quantidades e valores corretos",
    "CA04": "Checkout permite revisar dados e pedido antes da confirmação",
    "CA05": "Contato valida campos obrigatórios e confirma o envio válido",
}

# impacto = (quem é prejudicado, como, norma/princípio a verificar)
CASOS = [
    dict(
        id="CT01", titulo="Cadastro válido", fluxo=1, ca="CA01", tecnica="PE",
        dados="Dados fictícios válidos e e-mail novo.",
        passos="Preencher o cadastro e enviar.",
        esperado="Conta criada e mensagem “Account Created!”.",
        evidencia="CT01_cadastro.png", severidade="Alta",
        impacto=("Novos clientes",
                 "Não conseguem criar conta e ficam sem acesso a compras e pedidos.",
                 "Disponibilidade do serviço (ISO 25010: adequação funcional)"),
        recomendacao="Monitorar o fluxo de cadastro com teste automatizado a cada versão.",
    ),
    dict(
        id="CT02", titulo="E-mail já cadastrado", fluxo=1, ca="CA01", tecnica="PE",
        dados="E-mail usado em conta de teste existente.",
        passos="Tentar cadastrar novamente com o mesmo e-mail.",
        esperado="Cadastro recusado e mensagem de e-mail já utilizado.",
        evidencia="CT02_email_existente.png", severidade="Alta",
        impacto=("Titulares dos dados",
                 "Contas duplicadas ou sobrescritas; uma pessoa pode assumir a conta de outra.",
                 "LGPD art. 46 (segurança dos dados)"),
        recomendacao="Garantir unicidade do e-mail no servidor, não só na tela.",
    ),
    dict(
        id="CT03", titulo="Login com senha errada", fluxo=1, ca="CA01", tecnica="PE",
        dados="E-mail correto e senha incorreta.",
        passos="Tentar entrar na conta.",
        esperado="Acesso negado e mensagem de erro.",
        evidencia="CT03_login_invalido.png", severidade="Crítica",
        impacto=("Titulares da conta",
                 "Acesso indevido a dados pessoais, endereço e histórico de compras.",
                 "LGPD art. 6º, VII e art. 46 (segurança)"),
        recomendacao="Nunca autenticar com credencial inválida; registrar tentativas e limitar repetições.",
    ),
    dict(
        id="CT04", titulo="Busca de produto", fluxo=2, ca="CA02", tecnica="PE",
        dados="Termo de produto existente (“Blue Top”).",
        passos="Pesquisar o termo na página de produtos.",
        esperado="Resultados relacionados ao termo aparecem.",
        evidencia="CT04_busca.png", severidade="Média",
        impacto=("Consumidores",
                 "Não encontram o produto desejado ou veem itens sem relação com a busca.",
                 "CDC art. 6º, III (informação adequada e clara)"),
        recomendacao="Testar a busca com termos existentes, inexistentes e com acentos/maiúsculas.",
    ),
    dict(
        id="CT05", titulo="Quantidade 0, 1 e 999", fluxo=3, ca="CA03", tecnica="VL",
        dados="Produto disponível; testar as três quantidades.",
        passos="Informar cada quantidade e tentar adicionar ao carrinho.",
        esperado=("Zero deve ser rejeitado ou não gerar item inválido; 1 deve ser aceito; "
                  "999 deve respeitar as regras do site."),
        evidencia="CT05_quantidades.png", severidade="Média",
        impacto=("Consumidores",
                 "Pedido com quantidade inválida ou total errado, gerando cobrança divergente.",
                 "CDC art. 6º, III e art. 31 (informação correta de quantidade e preço)"),
        recomendacao="Validar quantidade mínima e máxima no servidor e mostrar mensagem clara ao usuário.",
    ),
    dict(
        id="CT06", titulo="Dois produtos no carrinho", fluxo=3, ca="CA03", tecnica="—",
        dados="Dois produtos disponíveis.",
        passos="Adicionar os dois e abrir o carrinho.",
        esperado="Itens, quantidades, subtotais e total devem estar corretos.",
        evidencia="CT06_carrinho.png", severidade="Alta",
        impacto=("Consumidores",
                 "Valores errados no carrinho levam a cobrança maior ou menor do que o anunciado.",
                 "CDC art. 6º, III e art. 31 (preço correto)"),
        recomendacao="Calcular subtotais e total no servidor e conferi-los com teste automatizado.",
    ),
    dict(
        id="CT07", titulo="Contato sem e-mail", fluxo=5, ca="CA05", tecnica="PE",
        dados="Demais campos preenchidos; e-mail vazio.",
        passos="Tentar enviar o formulário.",
        esperado="Envio bloqueado ou campo de e-mail indicado como inválido.",
        evidencia="CT07_contato_sem_email.png", severidade="Baixa",
        impacto=("Usuários que pedem ajuda",
                 "A mensagem é enviada sem e-mail e nunca recebe resposta.",
                 "Boa prática de validação de entrada"),
        recomendacao="Validar campos obrigatórios no navegador e no servidor.",
    ),
    dict(
        id="CT08", titulo="Excluir conta", fluxo=1, ca="CA01", tecnica="—",
        dados="Conta de teste criada e usuário autenticado.",
        passos="Excluir a conta e tentar entrar novamente.",
        esperado="Sistema confirma exclusão e não permite novo acesso com a conta excluída.",
        evidencia="CT08_exclusao.png", severidade="Alta",
        impacto=("Titulares dos dados",
                 "Acreditam que seus dados foram eliminados, mas a conta continua acessível.",
                 "LGPD art. 18, VI (eliminação dos dados)"),
        recomendacao="Explicar o que é apagado na exclusão e testar que a conta realmente deixa de existir.",
    ),
    dict(
        id="CT09", titulo="Checkout", fluxo=4, ca="CA04", tecnica="—",
        dados="Produtos no carrinho e dados fictícios de entrega.",
        passos="Avançar para checkout, preencher endereço e revisar o pedido.",
        esperado=("Dados e itens devem aparecer corretamente antes da confirmação. "
                  "Não realizar pagamento real."),
        evidencia="CT09_checkout.png", severidade="Alta",
        impacto=("Consumidores",
                 "Entrega no endereço errado ou pedido com itens diferentes do escolhido.",
                 "LGPD art. 6º, V (qualidade dos dados) e CDC art. 6º, III"),
        recomendacao="Mostrar resumo completo do pedido antes da confirmação e testá-lo a cada versão.",
    ),
    dict(
        id="CT10", titulo="Contato com dados válidos", fluxo=5, ca="CA05", tecnica="PE",
        dados="Nome, e-mail, assunto e mensagem fictícios.",
        passos="Preencher o formulário e enviar.",
        esperado="Sistema apresenta confirmação de envio ou mensagem equivalente.",
        evidencia="CT10_contato.png", severidade="Média",
        impacto=("Usuários que pedem ajuda",
                 "Sem confirmação, não sabem se o contato foi enviado e podem ficar sem atendimento.",
                 "CDC art. 6º, III (informação clara)"),
        recomendacao="Sempre confirmar o envio com mensagem clara e testar o formulário após cada alteração.",
    ),
]

CASOS_POR_ID = {c["id"]: c for c in CASOS}

# Análise de risco geral (usada no cap. 5 mesmo quando não há defeitos)
RISCOS_GERAIS = [
    ("Cadastro pedir dados demais", "Usuários",
     "Exposição desnecessária de dados pessoais; observar o princípio da necessidade da LGPD."),
    ("Exclusão não apagar os dados", "Titulares dos dados",
     "O usuário pode acreditar que seus dados foram eliminados. Verificar o direito previsto na LGPD."),
    ("Carrinho ou checkout com valor errado", "Consumidores",
     "Pode causar divergência no pedido ou prejuízo financeiro, relacionado à proteção do consumidor."),
    ("Formulário não funcionar", "Usuários",
     "Pode impedir o contato com a empresa."),
]

RECOMENDACOES_GERAIS = [
    "Solicitar somente os dados necessários no cadastro.",
    "Validar quantidades e valores no carrinho e no checkout.",
    "Mostrar mensagens de erro claras.",
    "Explicar como os dados pessoais são usados e excluídos.",
    "Repetir os testes depois de corrigir um problema.",
]

ALUNOS = [
    "Bruno de Oliveira Lemos",
    "Eduardo da Silva Jorge",
    "Gustavo Souza Silva",
    "Marcos Vinicius Sobrinho Silva",
    "Wagner Souza dos Santos Júnior",
]

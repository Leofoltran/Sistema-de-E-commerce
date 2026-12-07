import getpass      # pede a senha sem mostrar o que a pessoa digita
import hashlib      # transforma a senha em um "código embaralhado" (hash)
import hmac         # compara dois hashes de forma segura
import os           # gera o "tempero" aleatório (salt)

try:
    import pwinput  # biblioteca externa (pip install pwinput): mostra * enquanto digita
except ImportError:
    pwinput = None  # se não estiver instalada, o programa continua funcionando sem ela

estoque = []     # a prateleira de produtos (criada UMA vez, fora das funções)
usuarios = []    # pessoas cadastradas (CPF = cliente, CNPJ = lojista)


# ---------------------------------------------------------------
# LEITURA DE SENHA (um lugar só para trocar o jeito de pedir a senha)
# ---------------------------------------------------------------
def pedir_senha(mensagem):
    if pwinput is not None:
        return pwinput.pwinput(prompt=mensagem, mask='*')    # mostra um * por tecla
    return getpass.getpass(mensagem)                         # plano B: senha invisível


# ---------------------------------------------------------------
# LEITURA SEGURA DE NÚMEROS
# ---------------------------------------------------------------
def ler_inteiro(mensagem):
    while True:
        try:
            valor = int(input(mensagem))
            if valor < 0:
                print('\nDigite um número inteiro positivo.\n')
                continue
            return valor
        except ValueError:
            print('\nDigite um número inteiro válido.\n')


def ler_float(mensagem):
    while True:
        try:
            valor = float(input(mensagem))
            if valor < 0:
                print('\nDigite um número positivo.\n')
                continue
            return valor
        except ValueError:
            print('\nDigite um número válido.\n')


# ---------------------------------------------------------------
# PRODUTOS
# ---------------------------------------------------------------
def cadastrar_produto(estoque):
    nome_produto = input('\nDigite o nome do produto: ')
    tamanho_produto = input('Digite o tamanho do produto em letra: ')
    cor_produto = input('Digite a cor do produto: ')
    quantidade_estoque = ler_inteiro('Digite a quantidade em estoque: ')
    valor_unitario = ler_float('Digite o valor unitário do produto: R$ ')
    produto = {
        'nome do produto': nome_produto.title().strip(),
        'tamanho': tamanho_produto.upper().strip(),
        'cor': cor_produto.title().strip(),
        'quantidade_estoque': quantidade_estoque,
        'valor_unitario': valor_unitario
    }
    estoque.append(produto)
    print('Produto cadastrado com sucesso!')


def mostrar_produtos(produtos, mensagem_vazia='Não há produtos cadastrados.'):
    # recebe QUALQUER lista de produtos (o estoque inteiro ou só os achados na busca)
    if not produtos:
        print(mensagem_vazia)
    else:
        for produto in produtos:
            print(f"\nNome: {produto['nome do produto']}, Tamanho: {produto['tamanho']}, Cor: {produto['cor']}, Quantidade em estoque: {produto['quantidade_estoque']}, Valor unitário: R$ {produto['valor_unitario']:.2f}")


def buscar_produto_por_nome(estoque):
    # esta função só BUSCA e DEVOLVE a lista. Quem mostra na tela é outra função.
    nome_busca = input('Digite o nome do produto que deseja buscar: ').title().strip()
    produtos_encontrados = []
    for produto in estoque:
        if produto['nome do produto'] == nome_busca:
            produtos_encontrados.append(produto)
    return produtos_encontrados


# ---------------------------------------------------------------
# USUÁRIOS (CADASTRO E LOGIN COM CPF/CNPJ, E-MAIL E SENHA)
# ---------------------------------------------------------------
def limpar_documento(texto):
    # deixa só os números: '123.456.789-01' vira '12345678901'
    so_numeros = ''
    for caractere in texto:
        if caractere.isdigit():
            so_numeros += caractere
    return so_numeros


def identificar_tipo(documento):
    # CPF tem 11 dígitos (cliente) e CNPJ tem 14 dígitos (lojista)
    if len(documento) == 11:
        return 'cliente'
    elif len(documento) == 14:
        return 'lojista'
    else:
        return None


def email_valido(email):
    # validação simples: confere o formato, não confere se o e-mail existe de verdade
    if ' ' in email:
        return False
    if email.count('@') != 1:
        return False
    parte_usuario, parte_dominio = email.split('@')    # 'ana@mail.com' vira 'ana' e 'mail.com'
    if parte_usuario == '':
        return False
    if '.' not in parte_dominio:
        return False
    if parte_dominio.startswith('.') or parte_dominio.endswith('.'):
        return False
    return True


def ler_email(mensagem):
    while True:
        email = input(mensagem).strip().lower()
        if email_valido(email):
            return email
        print('\nE-mail inválido. Exemplo: nome@dominio.com\n')


def ler_senha_nova():
    while True:
        senha = pedir_senha('Crie uma senha (mínimo 6 caracteres): ')
        if len(senha) < 6:
            print('\nA senha precisa ter pelo menos 6 caracteres.\n')
            continue
        confirmacao = pedir_senha('Confirme a senha: ')
        if senha != confirmacao:
            print('\nAs senhas não são iguais. Tente de novo.\n')
            continue
        return senha


def gerar_hash_senha(senha, salt=None):
    # NUNCA guardamos a senha em texto. Guardamos um "embaralhado" que não tem volta.
    if salt is None:
        salt = os.urandom(16)                  # tempero aleatório: 16 bytes
    hash_senha = hashlib.pbkdf2_hmac('sha256', senha.encode('utf-8'), salt, 200000)
    return salt.hex(), hash_senha.hex()        # .hex() transforma bytes em texto para guardar


def verificar_senha(senha_digitada, salt_hex, hash_guardado):
    # embaralha a senha digitada com o MESMO tempero e compara com o hash guardado
    _, hash_digitado = gerar_hash_senha(senha_digitada, bytes.fromhex(salt_hex))
    return hmac.compare_digest(hash_digitado, hash_guardado)


def buscar_usuario(usuarios, documento):
    for usuario in usuarios:
        if usuario['documento'] == documento:
            return usuario
    return None    # não achou ninguém com esse documento


def buscar_usuario_por_email(usuarios, email):
    for usuario in usuarios:
        if usuario['email'] == email:
            return usuario
    return None


def cadastrar_usuario(usuarios):
    print('\n--- Cadastro ---')
    documento = limpar_documento(input('Digite seu CPF (cliente) ou CNPJ (lojista): '))
    tipo = identificar_tipo(documento)

    if tipo is None:
        print('Documento inválido. O CPF tem 11 números e o CNPJ tem 14.')
        return

    if buscar_usuario(usuarios, documento) is not None:
        print('Este documento já está cadastrado. Faça o login.')
        return

    email = ler_email('Digite seu e-mail: ')
    if buscar_usuario_por_email(usuarios, email) is not None:
        print('Este e-mail já está cadastrado. Faça o login.')
        return

    nome = input('Digite seu nome: ').title().strip()
    senha = ler_senha_nova()
    salt, hash_senha = gerar_hash_senha(senha)

    usuario = {
        'documento': documento,
        'email': email,
        'nome': nome,
        'tipo': tipo,
        'salt': salt,
        'senha_hash': hash_senha      # a senha em si NÃO é guardada
    }
    usuarios.append(usuario)
    print(f'Cadastro realizado! Você foi cadastrado como {tipo}.')


def fazer_login(usuarios):
    print('\n--- Login ---')
    documento = limpar_documento(input('Digite seu CPF ou CNPJ: '))
    senha = pedir_senha('Digite sua senha: ')
    usuario = buscar_usuario(usuarios, documento)

    # a mensagem é a mesma nos dois casos: não revelamos se o erro foi no documento ou na senha
    if usuario is None or not verificar_senha(senha, usuario['salt'], usuario['senha_hash']):
        print('Documento ou senha incorretos.')
        return None
    return usuario


# ---------------------------------------------------------------
# MENUS
# ---------------------------------------------------------------
def opcao_lojista(estoque):
    opcao = 0
    while opcao != 5:
        print('\nBem-vindo ao menu do lojista!')
        print('\n1 - Cadastrar produto')
        print('2 - Consultar produtos')
        print('3 - Atualizar produto')
        print('4 - Excluir produto')
        print('5 - Sair para o menu principal')
        opcao = ler_inteiro('Digite a opção desejada: ')

        if opcao == 1:
            cadastrar_produto(estoque)
        elif opcao == 2:
            mostrar_produtos(estoque)
        elif opcao == 5:
            print('Voltando ao menu principal...')


def opcao_cliente(estoque):
    opcao = 0
    while opcao != 4:
        print('\nBem-vindo ao menu do cliente!')
        print('1 - Ver todos os produtos')
        print('2 - Buscar produto por nome')
        print('3 - Comprar produto')
        print('4 - Sair para o menu principal')
        opcao = ler_inteiro('Digite a opção desejada: ')

        if opcao == 1:
            mostrar_produtos(estoque)
        elif opcao == 2:
            produtos_encontrados = buscar_produto_por_nome(estoque)   # guarda a ficha que o funcionário entregou
            mostrar_produtos(produtos_encontrados, 'Produto não encontrado.')
        elif opcao == 4:
            print('Voltando ao menu principal...')


def entrada_principal(estoque, usuarios):
    entrada = 0
    while entrada != 3:
        print('\nBem-vindo ao Controle de Tráfego!')
        print('1 - Entrar')
        print('2 - Cadastrar-se')
        print('3 - Sair')
        entrada = ler_inteiro('Digite a opção desejada: ')

        if entrada == 1:
            usuario = fazer_login(usuarios)
            if usuario is not None:
                print(f"\nOlá, {usuario['nome']}!")
                if usuario['tipo'] == 'lojista':
                    opcao_lojista(estoque)
                else:
                    opcao_cliente(estoque)
        elif entrada == 2:
            cadastrar_usuario(usuarios)
        elif entrada == 3:
            print('Saindo do sistema...')
        else:
            print('Opção inválida. Tente novamente.\n')


if __name__ == '__main__':
    entrada_principal(estoque, usuarios)

class Lojista:
    def __init__(self, documento, email, nome, nome_da_loja):
        if len(documento) != 14 or not documento.isdigit():
            raise ValueError('Documento inválido, digite apenas números e com 14 dígitos.')
        self.documento = documento
        self.email = email
        self.nome = nome
        self.nome_da_loja = nome_da_loja

    def apresentar(self):
        return f'Olá, {self.nome}! Bem vindo(a) à {self.nome_da_loja}.'

    def menu(self, estoque):
        while True:
            print('\nBem-vindo ao menu do lojista!')
            print('\n1 - Cadastrar produto')
            print('2 - Consultar produtos')
            print('3 - Atualizar produto')
            print('4 - Excluir produto')
            print('5 - Sair para o menu principal')

            try:
                opcao = int(input('Digite a opção desejada: '))
            except ValueError:
                print('Opção inválida. Digite um número de 1 a 5.')
                continue

            if opcao == 5:
                print('Voltando ao menu principal...')
                break
            elif opcao in (1, 2, 3, 4):
                print('Esta opção ainda não está implementada.')
            else:
                print('Opção inválida. Digite um número de 1 a 5.')

    def documento_formatado(self):
        if len(self.documento) == 14 and self.documento.isdigit():
            return f'{self.documento[:2]}.{self.documento[2:5]}.{self.documento[5:8]}/{self.documento[8:12]}-{self.documento[12:]}'

if __name__=='__main__':
        try:
            leo = Lojista('abcdefghijklmn',  'leo@makefarm.com', 'Leo', 'MakeFarm')
            print(leo.nome)
            print(leo.apresentar())
            print(leo.documento_formatado())
        except ValueError as erro:
                print('Cadastro Recusado:', erro)
        try:
            larissa = Lojista('98765432000188', 'larissa@makefarm.com', 'Larissa', 'MakeFarm')
            print(larissa.nome)
            print(larissa.apresentar())
            print(larissa.documento_formatado())
        except ValueError as erro:
            print('Cadastro Recusado:', erro)
        

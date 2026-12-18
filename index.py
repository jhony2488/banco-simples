from abc import ABC, abstractmethod
import json

class Cliente:
    def __init__(self, nome, cpf):
        self.__nome = nome
        self.__cpf = cpf                  

    @property
    def nome(self):
        return self.__nome

    @property
    def cpf(self):
        return self.__cpf

    
class Conta(ABC):
    def __init__(self, numero, cliente):
        self.__numero = numero
        self.__cliente = cliente
        self.__saldo = 0
    @property
    def numero(self):
        return self.__numero

    @property
    def cliente(self):
        return self.__cliente

    @property
    def saldo(self):
        return self.__saldo
    def _alterar_saldo(self, valor):
        self.__saldo += valor
    def depositar(self, valor):
            if valor > 0:
               self._alterar_saldo(valor)
            else:
               print("Valor inválido para depósito.")
               raise ValueError("Valor inválido para depósito.")

    @abstractmethod
    def sacar(self, valor):
        pass
    def to_dict(self):
        return {
             "tipo": "corrente" if isinstance(self, ContaCorrente) else "poupanca",
                        "numero": self.__numero,
                        "saldo": self.__saldo,
                        "cliente_nome": self.__cliente.nome,
                        "cliente_cpf": self.__cliente.cpf,
        }
    
class ContaCorrente(Conta):
    def __init__(self, numero, cliente, limite):
        super().__init__(numero,cliente)
        self.__limite=limite

    @property
    def limite(self):
          return self.__limite
    def sacar(self, valor):
        if valor >0 and valor<= self.saldo and valor<= self.limite:
            self._alterar_saldo(-valor)

class ContaPoupanca(Conta):
     def __init__(self, numero, cliente, taxa_juros):
        super().__init__(numero,cliente)
        self.__taxa_juros=taxa_juros
     def sacar(self, valor):
        if valor >0 and valor<= self.saldo :
            self._alterar_saldo(-valor)

     def aplicar_juros(self):
         juros= self.saldo * self.__taxa_juros

         self._alterar_saldo(juros)
    

class Banco:
    def __init__(self):
        self.__contas: list[Conta]=[]
        self.__nome=''
        self.__arquivo='index.json'

        self.carregar_dados()

    def adicionar_conta(self, conta:Conta):
            self.__contas.append(conta)

    def buscar_conta(self, numero):
          conta= filter(lambda c: c.numero==numero, self.__contas)
          return list(conta)

    def listar_contas(self):
        return self.__contas

    def depositar_em_conta(self, numero_conta, valor):
     contas = self.buscar_conta(numero_conta)
     if contas:
        conta = contas[0]
        conta.depositar(valor)
        self.salvar_dados()
     else:
        print(f"Conta {numero_conta} não encontrada.")
    def sacar_de_conta(self, numero_conta, valor):
     contas = self.buscar_conta(numero_conta)
     if contas:
        conta = contas[0]
        conta.sacar(valor)
        self.salvar_dados()
     else:
        print(f"Conta {numero_conta} não encontrada.")

    def salvar_dados(self):
      dados = [conta.to_dict() for conta in self.__contas]
      with open(self.__arquivo, 'w') as f:
        json.dump(dados, f)


    def carregar_dados(self):
        try:
            with open(self.__arquivo, 'r', encoding='utf-8') as f:
                conteudo = f.read().strip()
                if not conteudo:
                    return
                dados = json.loads(conteudo)
                for conta_data in dados:
                    numero = conta_data['numero']
                    saldo = conta_data['saldo']
                    cliente = Cliente(
                        conta_data.get('cliente_nome', 'Nome Padrão'),
                        conta_data.get('cliente_cpf', '000.000.000-00')
                    )
                    if conta_data.get('tipo') == 'poupanca':
                        conta = ContaPoupanca(numero, cliente, conta_data.get('taxa_juros', 0.01))
                    else:
                        conta = ContaCorrente(numero, cliente, conta_data.get('limite', 1000))
                    conta._alterar_saldo(saldo)
                    self.adicionar_conta(conta)
        except FileNotFoundError:
            print("Arquivo de dados não encontrado. Nenhuma conta carregada.")

banco = Banco()

while True:
    print("\n=== Menu do Banco ===")
    print("1. Adicionar Conta Corrente")
    print("2. Adicionar Conta Poupança")
    print("3. Listar Contas")
    print("4. Depositar em Conta")
    print("5. Sacar de Conta")
    print("6. Aplicar Juros em Conta Poupança")
    print("7. Sair")

    opcao = input("Escolha uma opção: ")

    if opcao == '1':
        numero = input("Número da conta: ")
        nome_cliente = input("Nome do cliente: ")
        cpf_cliente = input("CPF do cliente: ")
        limite = float(input("Limite da conta corrente: "))
        cliente = Cliente(nome_cliente, cpf_cliente)
        conta_corrente = ContaCorrente(numero, cliente, limite)
        banco.adicionar_conta(conta_corrente)
        banco.salvar_dados()
        print(f"Conta Corrente {numero} adicionada com sucesso.")

    elif opcao == '2':
        numero = input("Número da conta: ")
        nome_cliente = input("Nome do cliente: ")
        cpf_cliente = input("CPF do cliente: ")
        taxa_juros = float(input("Taxa de juros da conta poupança (em decimal): "))
        cliente = Cliente(nome_cliente, cpf_cliente)
        conta_poupanca = ContaPoupanca(numero, cliente, taxa_juros)
        banco.adicionar_conta(conta_poupanca)
        banco.salvar_dados()
        print(f"Conta Poupança {numero} adicionada com sucesso.")

    elif opcao == '3':
        contas = banco.listar_contas()
        if contas:
            for conta in contas:
                tipo_conta = "Corrente" if isinstance(conta, ContaCorrente) else "Poupança"
                print(f"Conta {conta.numero} - Tipo: {tipo_conta} - Saldo: {conta.saldo:.2f}")
        else:
            print("Nenhuma conta cadastrada.")

    elif opcao == '4':
        numero_conta = input("Número da conta para depósito: ")
        valor = float(input("Valor a depositar: "))
        try:
            banco.depositar_em_conta(numero_conta, valor)
            print(f"Depósito de {valor:.2f} realizado na conta {numero_conta}.")
        except ValueError as e:
            print(e)
    elif opcao == '5':
        numero_conta = input("Número da conta para saque: ")
        valor = float(input("Valor a sacar: "))
        try:
            banco.sacar_de_conta(numero_conta, valor)
            print(f"Saque de {valor:.2f} realizado na conta {numero_conta}.")
        except ValueError as e:
            print(e)   

    elif opcao == '6':
        numero_conta = input("Número da conta poupança para aplicar juros: ")
        contas = banco.buscar_conta(numero_conta)
        if contas:
            conta = contas[0]
            if isinstance(conta, ContaPoupanca):
                conta.aplicar_juros()
                banco.salvar_dados()
                print(f"Juros aplicados na conta poupança {numero_conta}. Novo saldo: {conta.saldo:.2f}")
            else:
                print(f"A conta {numero_conta} não é uma conta poupança.")
        else:
            print(f"Conta {numero_conta} não encontrada.")       

    elif opcao == '7':
        print("Saindo do sistema.")
        break

print("Programa encerrado.")
print("Fim")

print("jhony")

print("Artrhur")
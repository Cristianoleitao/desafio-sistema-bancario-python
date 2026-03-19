from abc import ABC, abstractmethod
from datetime import datetime

class Cliente:
    def __init__(self, endereco):
        self.endereco = endereco
        self.contas = []

    def realizar_transacao(self, conta, transacao):
        transacao.registrar(conta)

    def adicionar_conta(self, conta):
        self.contas.append(conta)

class PessoaFisica(Cliente):
    def __init__(self, nome, cpf, data_nascimento, endereco):
        super().__init__(endereco)
        self.nome = nome
        self.cpf = cpf
        self.data_nascimento = data_nascimento

class Conta:
    def __init__(self, cliente, numero, agencia="0001"):
        self._saldo = 0.0
        self.numero = numero
        self.agencia = agencia
        self.cliente = cliente
        self.historico = Historico()

    def saldo(self):
        return self._saldo

    def sacar(self, valor):
        if valor > self._saldo:
            print("Saldo insuficiente.")
            return False
        if valor <= 0:
            print("Valor inválido.")
            return False

        self._saldo -= valor
        print(f"Saque realizado: R$ {valor:.2f}")
        return True

    def depositar(self, valor):
        if valor <= 0:
            print("Valor inválido.")
            return False

        self._saldo += valor
        print(f"Depósito realizado: R$ {valor:.2f}")
        return True


class ContaCorrente(Conta):
    def __init__(self, cliente, numero, limite=500, limite_saques=3):
        super().__init__(cliente, numero)
        self.limite = limite
        self.limite_saques = limite_saques
        self.saques_realizados = 0

    def sacar(self, valor):
        if self.saques_realizados >= self.limite_saques:
            print("Limite de saques atingido.")
            return False

        if valor > (self._saldo + self.limite):
            print("Limite insuficiente.")
            return False

        sucesso = super().sacar(valor)
        if sucesso:
            self.saques_realizados += 1

        return sucesso

class Historico:
    def __init__(self):
        self.transacoes = []

    def adicionar_transacao(self, transacao):
        self.transacoes.append({
            "tipo": transacao.__class__.__name__,
            "valor": transacao.valor,
            "data": datetime.now()
        })

    def mostrar(self):
        if not self.transacoes:
            print("Nenhuma transação realizada.")
            return

        for t in self.transacoes:
            print(f"{t['data'].strftime('%d/%m/%Y %H:%M:%S')} - {t['tipo']}: R$ {t['valor']:.2f}")

class Transacao(ABC):
    @abstractmethod
    def registrar(self, conta):
        pass

class Deposito(Transacao):
    def __init__(self, valor):
        self.valor = valor

    def registrar(self, conta):
        if conta.depositar(self.valor):
            conta.historico.adicionar_transacao(self)

class Saque(Transacao):
    def __init__(self, valor):
        self.valor = valor

    def registrar(self, conta):
        if conta.sacar(self.valor):
            conta.historico.adicionar_transacao(self)

def encontrar_cliente(cpf, clientes):
    for cliente in clientes:
        if cliente.cpf == cpf:
            return cliente
    return None

def selecionar_conta(cliente):
    if not cliente.contas:
        print("Cliente não possui conta.")
        return None

    for conta in cliente.contas:
        print(f"Conta: {conta.numero} | Saldo: R$ {conta.saldo():.2f}")

    numero = int(input("Digite o número da conta: "))

    for conta in cliente.contas:
        if conta.numero == numero:
            return conta

    print("Conta não encontrada.")
    return None

def menu():
    return """
========= MENU =========
[nu] Novo usuário
[nc] Nova conta
[lc] Listar contas
[d] Depositar
[s] Sacar
[e] Extrato
[q] Sair
=> """

def main():
    clientes = []
    numero_conta = 1

    while True:
        opcao = input(menu()).lower()

        if opcao == "nu":
            cpf = input("CPF: ")
            cliente = encontrar_cliente(cpf, clientes)

            if cliente:
                print("Cliente já existe.")
                continue

            nome = input("Nome: ")
            data_nascimento = input("Data de nascimento: ")
            endereco = input("Endereço: ")

            clientes.append(PessoaFisica(nome, cpf, data_nascimento, endereco))
            print("Cliente criado com sucesso!")

        elif opcao == "nc":
            cpf = input("CPF do cliente: ")
            cliente = encontrar_cliente(cpf, clientes)

            if not cliente:
                print("Cliente não encontrado.")
                continue

            conta = ContaCorrente(cliente, numero_conta)
            cliente.adicionar_conta(conta)
            numero_conta += 1

            print("Conta criada com sucesso!")

        elif opcao == "d":
            cpf = input("CPF: ")
            cliente = encontrar_cliente(cpf, clientes)

            if not cliente:
                print("Cliente não encontrado.")
                continue

            conta = selecionar_conta(cliente)
            if conta:
                valor = float(input("Valor do depósito: "))
                cliente.realizar_transacao(conta, Deposito(valor))

        elif opcao == "s":
            cpf = input("CPF: ")
            cliente = encontrar_cliente(cpf, clientes)

            if not cliente:
                print("Cliente não encontrado.")
                continue

            conta = selecionar_conta(cliente)
            if conta:
                valor = float(input("Valor do saque: "))
                cliente.realizar_transacao(conta, Saque(valor))

        elif opcao == "e":
            cpf = input("CPF: ")
            cliente = encontrar_cliente(cpf, clientes)

            if not cliente:
                print("Cliente não encontrado.")
                continue

            conta = selecionar_conta(cliente)
            if conta:
                print("\n====== EXTRATO ======")
                conta.historico.mostrar()
                print(f"\nSaldo: R$ {conta.saldo():.2f}")

        elif opcao == "lc":
            for cliente in clientes:
                for conta in cliente.contas:
                    print(f"Cliente: {cliente.nome} | Conta: {conta.numero} | Saldo: R$ {conta.saldo():.2f}")

        elif opcao == "q":
            print("Saindo...")
            break

        else:
            print("Opção inválida!")

if __name__ == "__main__":
    main()
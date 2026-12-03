"""Dados FICTÍCIOS para os testes. Nunca usar e-mail, CPF, telefone ou senha reais."""
import random
import time
from dataclasses import dataclass


@dataclass
class Usuario:
    nome: str
    email: str
    senha: str
    primeiro_nome: str
    sobrenome: str
    empresa: str
    endereco: str
    endereco2: str
    pais: str
    estado: str
    cidade: str
    cep: str
    telefone: str
    dia: int = 10
    mes: int = 5
    ano: int = 1995
    conta_ativa: bool = False  # True quando a conta existe no site (usado na limpeza)


def novo_usuario() -> Usuario:
    """Cria um usuário novo com e-mail único (example.com é domínio reservado para testes)."""
    sufixo = f"{int(time.time())}{random.randint(100, 999)}"
    return Usuario(
        nome=f"TesteQA{sufixo[-7:]}",
        email=f"qa.grupo5.{sufixo}@example.com",
        senha="SenhaFicticia#2026",
        primeiro_nome="Teste",
        sobrenome=f"QA{sufixo[-5:]}",
        empresa="Empresa Ficticia",
        endereco="Rua Ficticia 100",
        endereco2="Apto 12",
        pais="Canada",  # o site só oferece 7 países; usamos um deles
        estado="Estado Ficticio",
        cidade="Cidade Ficticia",
        cep="01000000",
        telefone="11900000000",
    )


SENHA_ERRADA = "SenhaErrada#999"

from getpass import getpass

from dados import criar_admin


def main():
    email = input("E-mail do administrador: ")
    senha = getpass("Senha: ")
    if senha != getpass("Confirme a senha: "):
        raise SystemExit("As senhas não coincidem.")
    try:
        criar_admin(email, senha)
    except (ValueError, OSError) as erro:
        raise SystemExit(str(erro)) from None
    print("Conta de administrador criada.")


if __name__ == "__main__":
    main()

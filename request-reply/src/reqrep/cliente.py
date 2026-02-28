import json
import zmq


def solicitar(socket, payload):
    socket.send_string(json.dumps(payload, ensure_ascii=False))
    resposta_bruta = socket.recv_string()
    return json.loads(resposta_bruta)


def mostrar_tarefas(tarefas):
    if not tarefas:
        print("Nenhuma tarefa cadastrada.")
        return

    print("\nTarefas:")
    for tarefa in tarefas:
        print(f"- [{tarefa['id']}] {tarefa['descricao']}")


def main():
    context = zmq.Context()
    socket = context.socket(zmq.REQ)
    socket.connect("tcp://broker:5555")

    print("Gerenciador de tarefas (Request-Reply com ZeroMQ)")

    while True:
        print("\nEscolha uma opção:")
        print("1 - Adicionar tarefa")
        print("2 - Remover tarefa")
        print("3 - Listar tarefas")
        print("4 - Sair")
        opcao = input("> ").strip()

        if opcao == "1":
            descricao = input("Descrição da tarefa: ").strip()
            if not descricao:
                print("Descrição inválida.")
                continue

            resposta = solicitar(socket, {"action": "ADD", "descricao": descricao})
            print(resposta["message"])

        elif opcao == "2":
            identificador = input("ID da tarefa para remover: ").strip()
            if not identificador.isdigit():
                print("ID inválido.")
                continue

            resposta = solicitar(socket, {"action": "REMOVE", "id": int(identificador)})
            print(resposta["message"])

        elif opcao == "3":
            resposta = solicitar(socket, {"action": "LIST"})
            if resposta["status"] == "ok":
                mostrar_tarefas(resposta["tasks"])
            else:
                print(resposta["message"])

        elif opcao == "4":
            print("Encerrando cliente.")
            break

        else:
            print("Opção inválida.")


if __name__ == "__main__":
    main()

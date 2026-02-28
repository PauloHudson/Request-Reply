import json
import zmq


def responder_ok(message, **kwargs):
    payload = {"status": "ok", "message": message}
    payload.update(kwargs)
    return payload


def responder_erro(message):
    return {"status": "error", "message": message}


def main():
    context = zmq.Context()
    socket = context.socket(zmq.REP)
    socket.connect("tcp://broker:5556")

    tarefas = []
    proximo_id = 1

    while True:
        mensagem = socket.recv_string()

        try:
            requisicao = json.loads(mensagem)
        except json.JSONDecodeError:
            socket.send_string(json.dumps(responder_erro("Formato de requisição inválido."), ensure_ascii=False))
            continue

        acao = requisicao.get("action")

        if acao == "ADD":
            descricao = str(requisicao.get("descricao", "")).strip()
            if not descricao:
                resposta = responder_erro("Descrição da tarefa é obrigatória.")
            else:
                tarefa = {"id": proximo_id, "descricao": descricao}
                tarefas.append(tarefa)
                resposta = responder_ok(f"Tarefa [{proximo_id}] adicionada com sucesso.", task=tarefa)
                proximo_id += 1

        elif acao == "REMOVE":
            tarefa_id = requisicao.get("id")
            if not isinstance(tarefa_id, int):
                resposta = responder_erro("ID da tarefa inválido.")
            else:
                indice = next((i for i, tarefa in enumerate(tarefas) if tarefa["id"] == tarefa_id), None)
                if indice is None:
                    resposta = responder_erro("Tarefa não encontrada.")
                else:
                    tarefa_removida = tarefas.pop(indice)
                    resposta = responder_ok(
                        f"Tarefa [{tarefa_removida['id']}] removida com sucesso.",
                        task=tarefa_removida,
                    )

        elif acao == "LIST":
            resposta = responder_ok("Lista de tarefas recuperada.", tasks=tarefas)

        else:
            resposta = responder_erro("Ação inválida. Use ADD, REMOVE ou LIST.")

        socket.send_string(json.dumps(resposta, ensure_ascii=False))


if __name__ == "__main__":
    main()


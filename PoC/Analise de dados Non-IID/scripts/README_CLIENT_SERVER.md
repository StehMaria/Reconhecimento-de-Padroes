# Arquitetura Cliente-Servidor Federada Real via TCP/IP (`CIC-IDS2017` + `CSE-CIC-IDS2018`)

Este documento descreve a **Parte 2** do projeto (`local/fl_real_network_cluster.py`), que implementa uma arquitetura distribuída real de Aprendizado Federado baseada em **sockets TCP/IP** com serialização binária de tensores PyTorch e telemetria de rede em tempo real.

![Arquitetura Cliente-Servidor Federada](./images/diagrama.jpeg)

---

## 1. Como a Arquitetura Funciona

Diferentemente de simulações em memória, o servidor central e os clientes operam como **processos independentes de sistema operacional** comunicando-se via rede:

* **Servidor Central (`--role server`):** Escuta conexões TCP/IP na porta configurada (padrão `9095`), transmite o `state_dict` global para os clientes, recebe as atualizações locais, agrega os pesos via `FedAvg` ou `FedProx`, mede o volume exato de tráfego (Megabytes de *Downlink* e *Uplink*) e a latência por rodada, e avalia o motor híbrido no espaço latente ($k$-NN Euclidiano e Mahalanobis regularizado por Ledoit-Wolf).
* **Processos Clientes (`--role client`):** Cada cliente carrega exclusivamente seu *shard* privado (`federated_shards/client_k.pt`), conecta ao servidor via socket TCP/IP, executa o treinamento local (SGD + termo proximal) e devolve os pesos atualizados pela rede, garantindo isolamento físico dos dados (*Zero Raw Data Leak*).
* **Protocolo de Framing Binário:** Cada mensagem trafegada pelo stream TCP é precedida por um cabeçalho de $8\text{ bytes}$ (`uint64` *big-endian*) informando o tamanho exato do payload binário serializado, garantindo integridade mesmo sob fragmentação de pacotes.

---

## 2. Modos de Execução

> **Pré-requisito:** Execute os comandos a partir da pasta `local/` (ou utilize o orquestrador unificado `local/orquestrador_unificado_local.py`).

### Opção A: Modo Cluster Automático (Servidor + Clientes em 1 comando)
Prepara os *shards* isolados, sobe o servidor TCP em segundo plano e dispara os $K$ processos clientes automaticamente:

```bash
cd local
python3 fl_real_network_cluster.py \
    --role cluster \
    --dir_2017 "/caminho/para/CIC-IDS2017" \
    --dir_2018 "/caminho/para/CIC-IDS2018" \
    --num_clients 6 \
    --alpha 0.1 \
    --rounds 10 \
    --local_epochs 2 \
    --mu_prox 0.05 \
    --port 9095 \
    --output_dir "../results_2017_2018"
```

*(Para validação rápida sem os arquivos CSV, adicione `--synthetic_demo`.)*

### Opção B: Modo Manual Multi-Terminal (ou Máquinas Diferentes na Rede)

**1. Preparar os *shards* isolados em disco:**
```bash
cd local
python3 fl_real_network_cluster.py \
    --role prepare \
    --dir_2017 "/caminho/para/CIC-IDS2017" \
    --dir_2018 "/caminho/para/CIC-IDS2018" \
    --num_clients 4 \
    --alpha 0.1 \
    --shard_dir "../federated_shards"
```

**2. No Terminal 1, iniciar o Servidor Central TCP/IP:**
```bash
python3 fl_real_network_cluster.py \
    --role server \
    --host 0.0.0.0 \
    --port 9095 \
    --num_clients 4 \
    --rounds 5 \
    --mu_prox 0.05 \
    --shard_dir "../federated_shards" \
    --output_dir "../results_2017_2018"
```

**3. Nos Terminais 2 a 5, iniciar cada Cliente apontando para o IP do Servidor:**
```bash
# Terminal 2 (Cliente 0):
python3 fl_real_network_cluster.py --role client --client_id 0 --host 127.0.0.1 --port 9095 --rounds 5 --shard_dir "../federated_shards" --client_loop_rounds

# Terminal 3 (Cliente 1):
python3 fl_real_network_cluster.py --role client --client_id 1 --host 127.0.0.1 --port 9095 --rounds 5 --shard_dir "../federated_shards" --client_loop_rounds

# Terminal 4 (Cliente 2):
python3 fl_real_network_cluster.py --role client --client_id 2 --host 127.0.0.1 --port 9095 --rounds 5 --shard_dir "../federated_shards" --client_loop_rounds

# Terminal 5 (Cliente 3):
python3 fl_real_network_cluster.py --role client --client_id 3 --host 127.0.0.1 --port 9095 --rounds 5 --shard_dir "../federated_shards" --client_loop_rounds
```

---

## 3. Artefatos Gerados

Ao concluir, o servidor salva na pasta de saída configurada (`results_2017_2018/`):
* `network_telemetry_log.csv` e `table_network_telemetry.tex`: métricas por rodada (`MB_Downlink_TX`, `MB_Uplink_RX`, `Cumulative_Traffic_MB`, `Round_Latency_Sec`, `Softmax_MacroF1`, `kNN_Mahalanobis_MacroF1` e `FDR`).
* `fig7_network_bandwidth_and_latency.png`: gráfico em $300\text{ DPI}$ de eficiência de comunicação ($\text{Macro-F1}$ vs. Megabytes trafegados) e latência por rodada.
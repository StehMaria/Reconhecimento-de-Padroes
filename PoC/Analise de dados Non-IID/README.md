# Distributed Federated NIDS: Real TCP/IP Client-Server Architecture & Latent Space Pattern Recognition (`CIC-IDS2017` + `CSE-CIC-IDS2018`)

Este módulo implementa a **Arquitetura Distribuída Cliente-Servidor Real via Sockets TCP/IP** (`fl_real_network_cluster.py`) para Detecção de Intrusão em Redes Federada sob condições severas de heterogeneidade estatística (**Não-IID**).

Diferentemente de simulações puramente em memória, cada **Cliente Federado** e o **Servidor Central de Agregação** operam como processos independentes de sistema operacional que se comunicam exclusivamente através de **streams TCP/IP** com serialização binária de tensores (`Length-Prefixed Binary Tensor Framing`), contabilizando o volume exato de tráfego de rede em Megabytes ($\text{MB}$) e a latência de sincronização por rodada.

---

## 1. Visão Geral da Arquitetura de Rede

![Arquitetura Cliente-Servidor Federada](./images/diagrama.jpeg)


### Principais Características de Engenharia e Segurança
* **Isolamento Físico de Shards (Zero Data Leakage):** Os dados brutos de tráfego de cada cliente são particionados em arquivos independentes (`federated_shards/client_k.pt`). Nenhum processo cliente tem acesso aos arquivos dos demais clientes ou ao conjunto de teste do servidor.
* **Protocolo de Framing Binário sobre TCP (`send_framed_msg` / `recv_framed_msg`):** Como o protocolo TCP é orientado a *stream* (onde pacotes grandes de pesos neurais são fragmentados em múltiplos segmentos MTU), cada mensagem começa com um cabeçalho `uint64` *big-endian* de $8\text{ bytes}$ (`>Q`) indicando o tamanho exato do buffer serializado, garantindo reconstrução íntegra dos tensores.
* **Telemetria Real de Comunicação (`network_telemetry_log.csv`):** O servidor registra, a cada rodada $r \in \{1, \dots, R\}$, o tráfego de *Downlink* ($\text{MB}$ enviados do servidor aos clientes), *Uplink* ($\text{MB}$ enviados dos clientes ao servidor), tráfego acumulado e tempo de *Round-Trip* (latência de treinamento + rede).
* **Desacoplamento no Servidor (Motor Latente de Mahalanobis Ledoit-Wolf):** Ao final de cada rodada de agregação TCP, o servidor avalia tanto o cabeçalho `Softmax` global quanto os classificadores baseados em distância ($k$-NN Euclidiano e $k$-NN Mahalanobis regularizado por Ledoit-Wolf) sobre os *deep embeddings* ($\mathbb{R}^{64}$).

---

## 2. Estrutura de Arquivos do Repositório






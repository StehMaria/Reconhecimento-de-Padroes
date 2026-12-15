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





## 3. Checklist de Aderência — Proposta Validada vs. Entregas do Projeto

Esta seção apresenta o mapeamento entre o escopo validado, os requisitos formais do roteiro da atividade e os artefatos efetivamente implementados e validados neste repositório.

---

### Mapeamento: Validação × Entregas Realizadas

| Item Proposto no E-mail | Entrega Efetivada no Projeto | Evidência / Artefato no Repositório | Status |
| :--- | :--- | :--- | :---: |
| **Base unificada CIC-IDS2017 + CSE-CIC-IDS2018** | Harmonização canônica de 17 arquivos CSV (8 de 2017 + 9 de 2018), remoção de cabeçalhos espúrios/NaN/Inf, filtro de variância nula ($77 \to 68$ atributos ativos), $601.393$ fluxos validados em $7$ macro-classes e *split* 70/15/15 estratificado por `(Classe, Ano)`. | `scripts/local/federated_ids_pattern_recognition.py`<br>`scripts/colab/base.ipynb`<br>Artigo (Seções 4.1 e 5.1; Tabelas 2 e 11) | ✅ |
| **Aprendizado Federado sob dados Não-IID em NIDS** | Comparação controlada entre baseline centralizado (`Standard_ERM`), `FedAvg` ($\mu = 0{,}0$) e `FedProx` ($\mu = 0{,}05$) sob partições Dirichlet ($\alpha \in \{1{,}0;\, 0{,}1\}$) e Silos Naturais inter-anuais ($2017 \leftrightarrow 2018$), incluindo arquitetura residual com `BatchNorm1d(track_running_stats=False)` e análise de convergência rodada a rodada. | `federated_2017_2018_experimental_results.csv`<br>`fig6_round_by_round_convergence.png`<br>Artigo (Seções 3.5, 4.2 e 5.7) | ✅ |
| **Geometria do espaço de embeddings ($\mathbb{R}^{64}$)** | Auditoria geométrica completa com Razão Discriminante de Fisher ($\text{FDR}$), Coeficiente de Silhueta, Índice de Davies-Bouldin ($\text{DBI}$), Contraste Relativo de Distância ($\text{RC} > 48$), Deriva Inter-Anual ($\Delta_{\text{drift}}^{17\leftrightarrow 18}$) e projeções topológicas **UMAP** comparando os 4 regimes. | `fig2_umap_tsne_latent_geometry.png`<br>`fig2_umap_grade_2x2.png`<br>Artigo (Seções 3.2, 3.4 e 5.3; Tabela 4) | ✅ |
| **Calibração probabilística** | Auditoria de superconfiança via $\text{ECE}$ (crescimento de $39{,}6\times$ em $\alpha = 0{,}1$: $0{,}0044 \to 0{,}1732$) e *Brier Score* ($0{,}0644 \to 0{,}3379$), diagramas de confiabilidade e mitigação pós-hoc via *Temperature Scaling* ($T^*$) reduzindo o $\text{ECE}$ em $100\%$ (6/6) dos regimes federados. | `fig4_reliability_diagrams_calibration.png`<br>`fig4_calibracao_grade_2x2.png`<br>Artigo (Seções 3.6 e 5.5; Tabela 6) | ✅ |
| **Classificadores baseados em distância ($k$-NN Mahalanobis, Cosseno e Euclidiana)** | Desacoplamento do cabeçalho linear e avaliação das três métricas sobre os *deep embeddings* congelados em $\mathbb{R}^{64}$, com estimação de covariância regularizada via **Ledoit-Wolf** e branqueamento espectral (Proposição 1), comparados contra baseline global SVM-RBF e ablação de $k \in \{1, 3, 5, 7, 11, 15, 21, 31\}$. | `scripts/local/generate_deep_analysis_plots.py`<br>`fig1_latent_classifier_recovery.png`<br>`fig5b_estabilidade_k_vizinhos.png`<br>Artigo (Seções 3.1, 3.3 e 5.2; Tabela 3) | ✅ |
| **Impacto em classes minoritárias (Softmax vs. abordagens métricas)** | Comprovação formal (*Classifier Head Drift* — Proposição 2) e empírica: recuperação global de $+63{,}32\text{ p.p.}$ em $\alpha = 0{,}1$ (`0,2271` $\to$ `0,8603`), resgatando integralmente as 4 classes zeradas pelo Softmax (`BruteForce`, `WebAttack`, `Botnet` e `Infiltration_Recon`: $0{,}0000 \to 0{,}7403$–$0{,}8857$) e retendo $96{,}0\%$ do teto centralizado em silos naturais (`0,8605`). | `table_per_class_attack_f1.csv`<br>`fig3_per_class_f1_and_confusion_matrix.png`<br>Artigo (Seção 5.4; Tabela 5) | ✅ |
| **Extensão 1 (Além do e-mail): Ablação de escassez de rótulos** | Curva de sensibilidade de $1\%$ ($80$ protótipos) a $100\%$ ($8.000$ protótipos), demonstrando recuperação para $0{,}7812$ (Cosseno) e $0{,}7482$ ($L_2$) já com $1\%$ de protótipos rotulados e saturação em $50\%$. | `table_ablation_scarcity.csv`<br>`fig5a_escassez_rotulos.png`<br>Artigo (Seção 5.6; Tabela 7) | ✅ |
| **Extensão 2 (Além do e-mail): Validação em rede real TCP/IP** | Implementação distribuída cliente-servidor com 6 processos isolados em *sockets* TCP/IP (porta `:9095`, enquadramento binário `uint64`), telemetria de $88{,}96\text{ MB}$ acumulados em 10 rodadas (latência média $63{,}11\text{ s}$) e recuperação de $0{,}1236 \to 0{,}8336$. | `scripts/local/fl_real_network_cluster.py`<br>`README_CLIENT_SERVER.md`<br>`images/diagrama.jpeg` · `fig7` · `network_telemetry_log.csv` | ✅ |

---

### Checklist de Conformidade

- [x] **Template LaTeX oficial:** Estruturado no `ArXiV_Template` (`arxiv.sty` + `math_commands.tex` + `references.bib`).
- [x] **Extensão mínima e máxima (15 a 40 páginas):** Artigo completo com 25 páginas compiladas (expansível para ~28 páginas com as figuras separadas).
- [x] **Seções obrigatórias incluídas:**
  - [x] Introdução (*Introduction*)
  - [x] Trabalhos Relacionados (*Related Work*) com quadro comparativo
  - [x] Fundamentação Teórica (*Theoretical Background*) com definições, 2 proposições formais e demonstrações
  - [x] Método Proposto (*Proposed Method*) com 2 algoritmos formais e arquitetura TCP/IP
  - [x] Experimentos Computacionais e Resultados (*Experiments and Results*) com 11 tabelas, 8 grupos de figuras, ablações e limitações
  - [x] Conclusões e Trabalhos Futuros (*Conclusions*)
  - [x] Referências (*References* — 40 referências clássicas e recentes compiladas via BibTeX)
  - [x] Reprodutibilidade (*Reproducibility* — link público do GitHub, semente fixa e guia passo a passo)
- [x] **Bibliotecas Python recomendadas:** `PyTorch`, `scikit-learn`, `scipy`, `pandas`, `matplotlib`, `umap-learn`.
- [x] **Códigos reproduzíveis (Local e Colab):** Scripts locais, orquestrador unificado, notebooks Colab (`base.ipynb` e `parte1_e_parte2.ipynb`) e modo `--synthetic_demo`.
- [x] **Apresentação formato conferência:** Deck de 15 slides em `.pptx` / `.pdf` e vídeo de 15 a 25 minutos.
- [ ] **Verificação final pré-entrega:**
  - [ ] Confirmar idioma final do PDF submetido (versão em inglês caso exigido estritamente pelo roteiro, ou confirmar aceite em português).
  - [ ] Subir o PDF final do artigo (`artigo/main.pdf`), o PDF da apresentação e o link do vídeo no YouTube no repositório GitHub.
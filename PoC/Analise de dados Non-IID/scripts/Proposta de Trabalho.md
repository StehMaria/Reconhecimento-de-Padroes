# Proposta de Trabalho Final — Disciplina de Reconhecimento de Padrões

**Título:** Como Dados Não-IID Deformam o Espaço Latente: Análise da Geometria de Embeddings, Métricas de Distância e Calibração Probabilística na Detecção de Intrusão Federada Multi-Domínio  
**Autora:** Stephanie Maria Braga  
**Programa:** Programa de Pós-Graduação em Ciência da Computação (PPGCC) — Universidade Federal de São Carlos (UFSCar)  
**Repositório do Projeto:** https://github.com/stehmaria/Reconhecimento-de-Padroes

---

## 1. Contextualização e Problema de Pesquisa

Sistemas de Detecção de Intrusão em Redes (*Network Intrusion Detection Systems* — NIDS) baseados em aprendizado profundo dependem tradicionalmente da centralização de grandes volumes de tráfego rotulado para aprender assinaturas complexas de ataques. Em cenários corporativos reais, entretanto, o compartilhamento de capturas brutas entre organizações ou centros de operações de segurança (SOCs) é frequentemente inviável por restrições legais (como LGPD e GDPR), sigilo de topologias internas e custos de transferência de gigabytes de logs.

O **Aprendizado Federado** (*Federated Learning* — FL) mitiga esse impedimento ao permitir que múltiplos clientes treinem um modelo compartilhado trocando apenas atualizações de parâmetros. Contudo, em cibersegurança, os dados distribuídos entre os participantes apresentam heterogeneidade severa (**Não-IID**), combinando forte desbalanceamento e assimetria de rótulos (*label distribution skew* — clientes expostos a ataques volumétricos distintos de clientes alvo de ataques furtivos e raros) com mudanças de domínio temporal e infraestrutural (*domain shift*).

Na literatura de segurança federada, a avaliação de algoritmos como `FedAvg` e `FedProx` costuma restringir-se à acurácia ou ao F1 global da camada linear de saída (`Softmax`), tratando a rede neural como uma caixa-preta. Esse recorte deixa em aberto três questões centrais da teoria de **Reconhecimento de Padrões**:

1. **Geometria Latente ($\text{RQ}_1$):** De que forma a heterogeneidade estatística Não-IID e o *domain shift* inter-anual deformam a separabilidade inter/intraclasse, a concentração de distâncias em alta dimensão e a topologia dos *deep embeddings* aprendidos pelas camadas intermediárias?
2. **Calibração Probabilística ($\text{RQ}_2$):** Em que magnitude a divergência de pesos entre silos heterogêneos degrada a confiabilidade das probabilidades preditas (superconfiança / *overconfidence*), e em que medida o escalonamento pós-hoc de temperatura (*Temperature Scaling*) mitiga esse efeito?
3. **Desacoplamento via Classificadores Métricos ($\text{RQ}_3$):** O colapso preditivo sob dados Não-IID decorre da falha estrutural do extrator de características ou do enviesamento dos hiperplanos da última camada linear (*Classifier Head Drift*)? Substituir o cabeçalho `Softmax` nativo por classificadores clássicos baseados em distância ($k$-NN com métricas Euclidiana, Cosseno e Mahalanobis regularizada) sobre as representações congeladas recupera a detecção de classes minoritárias?

---

## 2. Objetivos

### 2.1 Objetivo Geral
Investigar teórica, geométrica e empiricamente como o Aprendizado Federado sob heterogeneidade Não-IID e mudança de domínio deforma o espaço de *deep embeddings*, compromete a calibração probabilística e impacta a detecção de classes minoritárias em NIDS, propondo e validando um protocolo híbrido de desacoplamento baseado em classificadores métricos clássicos sobre representações federadas.

### 2.2 Objetivos Específicos
1. **Unificação e Harmonização Multi-Domínio:** Construir um pipeline determinístico capaz de alinhar estrutural e semanticamente os conjuntos públicos **CIC-IDS2017** (infraestrutura local) e **CSE-CIC-IDS2018** (infraestrutura em nuvem AWS), eliminando anomalias numéricas, atributos constantes e vazamento de dados.
2. **Modelagem Arquitetural e Treinamento Federado:** Projetar uma rede neural tabular residual que separe explicitamente o extrator de características $f_\theta(\mathbf{x}) \to \mathbb{R}^{64}$ do cabeçalho linear $g_\phi(\mathbf{z})$, protegida contra corrupção de estatísticas de *Batch Normalization* em silos heterogêneos, comparando `Standard_ERM` (centralizado), `FedAvg` e `FedProx`.
3. **Auditoria Geométrica e Visualização Topológica:** Quantificar a deformação do espaço latente por meio de métricas clássicas de Reconhecimento de Padrões (Razão Discriminante de Fisher — $\text{FDR}$, Coeficiente de Silhueta, Índice de Davies-Bouldin — $\text{DBI}$, Contraste Relativo de Distância — $\text{RC}$ e Deriva Latente Inter-Anual), apoiadas por projeções bidimensionais **UMAP**.
4. **Auditoria e Mitigação de Calibração Probabilística:** Medir o Erro de Calibração Esperado ($\text{ECE}$), o *Brier Score* multiclasse e os Diagramas de Confiabilidade antes e após a aplicação pós-hoc de *Temperature Scaling* ($T^*$) ajustado em partição de validação.
5. **Desacoplamento Métrico e Análise de Classes Minoritárias:** Substituir a camada `Softmax` agregada por classificadores $k$-NN equipados com distância Euclidiana ($L_2$), distância de Cosseno e distância de Mahalanobis regularizada pelo estimador analítico de **Ledoit-Wolf** (via branqueamento espectral), comparando-os com um classificador global SVM-RBF balanceado e auditando o desempenho individual em cada família de ataque por meio de matrizes de confusão.
6. **Estudos de Ablação e Dinâmica Temporal:** Avaliar a sensibilidade do motor latente à escassez de protótipos rotulados ($1\%$ a $100\%$), à variação do parâmetro de vizinhança $k \in \{1, 3, 5, 7, 11, 15, 21, 31\}$ e à evolução rodada a rodada da convergência e do $\text{FDR}$.
7. **Validação em Arquitetura Distribuída Real (TCP/IP):** Superar a limitação de simulações puramente em memória implementando uma arquitetura cliente-servidor real sobre *sockets* TCP/IP com processos isolados, *shards* privados em disco e coleta de telemetria real de banda (MB de *Downlink*/*Uplink*) e latência por rodada.

---

## 3. Metodologia e Protocolo Experimental

### 3.1 Conjunto de Dados Unificado e Cenários de Heterogeneidade
Serão processados integralmente os 8 arquivos CSV do **CIC-IDS2017** e os 9 arquivos CSV do **CSE-CIC-IDS2018**, harmonizados para um vocabulário canônico de atributos do `CICFlowMeter` (com filtragem de variância $\text{Var}(X_j) \le 10^{-8}$ resultando em $d = 68$ descritores comportamentais ativos) e unificados em $C = 7$ macro-classes semânticas: `Benign`, `DoS`, `DDoS`, `BruteForce`, `WebAttack`, `Botnet` e `Infiltration_Recon` (totalizando $601.393$ fluxos após amostragem estratificada por arquivo).

O particionamento global adotará divisão estratificada pelo par `(Classe, Ano)` em 70% treinamento, 15% validação e 15% teste, com `RobustScaler` ajustado exclusivamente no conjunto de treinamento. Para simular e testar a heterogeneidade Não-IID entre $K$ clientes federados, serão avaliados quatro regimes:
* **Baseline Centralizado (`Standard_ERM`):** limite superior de referência sem restrições de privacidade.
* **Dirichlet Moderado ($\text{Dir}_K(\alpha = 1{,}0)$):** heterogeneidade controlada moderada entre $K = 10$ clientes.
* **Dirichlet Extremo ($\text{Dir}_K(\alpha = 0{,}1)$):** especialização severa de cada cliente em poucas classes.
* **Silos Naturais Inter-Anuais (`Natural_Silos_2017_2018`):** alocação direta dos dias/arquivos de captura de 2017 e 2018 aos clientes, combinando *label skew* real e *domain shift* infraestrutural.

### 3.2 Arquitetura Neural, Motor Latente e Fundamentação Teórica
A rede `TabularPatternRecognitionNet` ($68 \to 256 \to \text{Res}(256) \to 128 \to 64 \to 7$, ativação `SiLU`, *Dropout* $0{,}15$ e `BatchNorm1d` com `track_running_stats=False`) será treinada via `FedAvg` ($\mu = 0{,}0$) e `FedProx` ($\mu = 0{,}05$) por $R = 10$ rodadas globais e $E = 2$ épocas locais.

No eixo teórico, o trabalho formalizará: (i) a **equivalência espectral** entre a distância de Mahalanobis regularizada por Ledoit-Wolf e a distância Euclidiana sobre *embeddings* branqueados ($\mathbf{W}_{\text{LW}} = \mathbf{V}\mathbf{\Lambda}^{1/2}\mathbf{V}^\top$), eliminando singularidades matriciais em $\mathbb{R}^{64}$ e acelerando consultas $k$-NN; e (ii) o mecanismo analítico de **supressão de hiperplanos minoritários** na agregação linear do `FedAvg` (*Classifier Head Drift*).

### 3.3 Métricas de Avaliação
* **Desempenho Discriminativo:** Macro-F1 (métrica primária frente ao desbalanceamento $> 148:1$), Acurácia Balanceada, F1 individual por família de ataque e Matrizes de Confusão normalizadas.
* **Geometria Latente:** $\text{FDR}$, Coeficiente de Silhueta, $\text{DBI}$, Contraste Relativo ($\text{RC}$), $\Delta_{\text{drift}}^{17\leftrightarrow 18}$ e projeções UMAP.
* **Calibração Probabilística:** $\text{ECE}$ (15 *bins*) pré e pós-*Temperature Scaling*, *Brier Score* multiclasse e Diagramas de Confiabilidade.
* **Eficiência Distribuída (Cluster TCP/IP):** Tráfego de *Downlink* e *Uplink* por rodada (MB), tráfego acumulado (MB), latência de sincronização (segundos) e curva de eficiência Macro-F1 × MB transmitidos.

---

## 4. Plano de Execução e Entregáveis

| Fase | Descrição das Atividades | Entregáveis Associados |
| :---: | :--- | :--- |
| **Fase 1** | Levantamento bibliográfico (Reconhecimento de Padrões clássico, FL Não-IID, métricas de distância, calibração e NIDS) e engenharia de harmonização dos datasets CIC-IDS2017 e CSE-CIC-IDS2018. | Pipeline base (`federated_ids_pattern_recognition.py`), `base.ipynb` e revisão estruturada da literatura. |
| **Fase 2** | Execução dos experimentos principais (Centralizado, Dirichlet $\alpha \in \{1{,}0;\, 0{,}1\}$ e Silos Naturais sob `FedAvg` e `FedProx`), auditoria geométrica, calibração e motor latente. | Tabela principal de resultados (`federated_2017_2018_experimental_results.csv`) e Figura 1. |
| **Fase 3** | Análise profunda e estudos de ablação: projeções UMAP, F1 por classe de ataque, matrizes de confusão, diagramas de confiabilidade, curva de escassez de rótulos (1%–100%), sensibilidade a $k$ e convergência por rodada. | `generate_deep_analysis_plots.py`, `parte1_e_parte2.ipynb`, Figuras 2 a 6 e tabelas detalhadas (CSV/LaTeX). |
| **Fase 4** | Engenharia e validação da arquitetura cliente-servidor real sobre *sockets* TCP/IP (porta `:9095`, protocolo binário de 8 bytes, isolamento físico de *shards* e telemetria). | `fl_real_network_cluster.py`, `README_CLIENT_SERVER.md`, `images/diagrama.jpeg`, `network_telemetry_log.csv` e Figura 7. |
| **Fase 5** | Redação do artigo científico completo no `ArXiV_Template` (LaTeX), organização do repositório reproduzível no GitHub e preparação da apresentação e vídeo em formato de conferência (15–25 min). | Artigo final em LaTeX/PDF (`artigo/main.tex` e `main.pdf`), guia de execução, slides de conferência e vídeo publicado no YouTube. |

---

## 5. Resultados Esperados e Contribuições

Espera-se demonstrar, com respaldo matemático e empírico sobre mais de $600$ mil fluxos reais de rede, que o colapso do Aprendizado Federado Não-IID em detecção de intrusões concentra-se majoritariamente na camada linear final (`Softmax`), enquanto o extrator de *deep embeddings* preserva estruturas locais de vizinhança suficientes para recuperar a detecção de ataques raros via classificadores métricos clássicos. Adicionalmente, o projeto entregará um arcabouço reproduzível — tanto em notebooks remotos (Google Colab) quanto em ambiente local e *cluster* TCP/IP real — capaz de servir como base para extensões futuras em nível de dissertação de mestrado (como integração do CIC-DDoS2019, aprendizado federado de protótipos e robustez contra ataques bizantinos).
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=========================================================================================
ORQUESTRADOR UNIFICADO LOCAL (TERMINAL WINDOWS / LINUX / MACOS)
Arquivo: scripts/run_all_local.py
=========================================================================================
Executa sequencialmente todo o pipeline científico (Base + Parte 1 + Parte 2) passando
os caminhos dos datasets diretamente via argumentos de linha de comando e, ao final,
compacta automaticamente todos os gráficos e tabelas em um arquivo `.zip`.

Exemplos de uso (a partir da pasta 'Análise de dados Non-IID'):
  1. Com datasets reais em qualquer pasta do PC:
     python scripts/run_all_local.py \
         --dir_2017 "C:/datasets/CIC-IDS2017" \
         --dir_2018 "C:/datasets/CIC-IDS2018" \
         --output_dir "./results_2017_2018"

  2. Pulando o experimento base (rodando apenas Parte 1 e Parte 2):
     python scripts/run_all_local.py \
         --dir_2017 "./data/CIC-IDS2017" \
         --dir_2018 "./data/CIC-IDS2018" \
         --skip_base

  3. Teste rápido em modo sintético (sem precisar dos CSVs):
     python scripts/run_all_local.py --synthetic_demo --rounds 3
=========================================================================================
"""

import os
import sys
import shutil
import argparse
import subprocess


def run_step(step_name: str, cmd: list, cwd: str) -> None:
    print("\n" + "=" * 80)
    print(f" EXECUTANDO: {step_name}")
    print(" Comando:", " ".join(cmd))
    print("=" * 80)
    result = subprocess.run(cmd, cwd=cwd)
    if result.returncode != 0:
        raise RuntimeError(f"Falha na etapa '{step_name}' (código de saída: {result.returncode}).")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Orquestrador Unificado Local: Executa Base + Parte 1 + Parte 2 e compacta em ZIP."
    )
    parser.add_argument("--dir_2017", type=str, default="./data/CIC-IDS2017", help="Caminho para a pasta com CSVs do CIC-IDS2017")
    parser.add_argument("--dir_2018", type=str, default="./data/CIC-IDS2018", help="Caminho para a pasta com CSVs do CSE-CIC-IDS2018")
    parser.add_argument("--output_dir", type=str, default="./results_2017_2018", help="Pasta de saída para gráficos e tabelas")
    parser.add_argument("--rounds", type=int, default=10, help="Número de rodadas federadas")
    parser.add_argument("--local_epochs", type=int, default=2, help="Épocas locais por rodada")
    parser.add_argument("--num_clients_base", type=int, default=10, help="Número de clientes na Base e Parte 1")
    parser.add_argument("--num_clients_tcp", type=int, default=6, help="Número de clientes TCP/IP na Parte 2")
    parser.add_argument("--max_rows_per_file", type=int, default=35000, help="Limite de linhas por CSV")
    parser.add_argument("--port", type=int, default=9095, help="Porta TCP do servidor na Parte 2")
    parser.add_argument("--skip_base", action="store_true", help="Pula o experimento base (federated_ids_pattern_recognition-v2.py)")
    parser.add_argument("--skip_part1", action="store_true", help="Pula a Parte 1 (generate_deep_analysis_plots.py)")
    parser.add_argument("--skip_part2", action="store_true", help="Pula a Parte 2 (fl_real_network_cluster.py)")
    parser.add_argument("--synthetic_demo", action="store_true", help="Executa em modo sintético sem precisar dos CSVs")
    parser.add_argument("--no_zip", action="store_true", help="Não compacta a pasta de resultados em .zip ao final")
    args = parser.parse_args()

    # Resolve caminhos absolutos antes de mudar o cwd para a pasta scripts/
    scripts_dir = os.path.dirname(os.path.abspath(__file__))
    dir_2017_abs = os.path.abspath(args.dir_2017)
    dir_2018_abs = os.path.abspath(args.dir_2018)
    output_dir_abs = os.path.abspath(args.output_dir)
    shard_dir_abs = os.path.abspath(os.path.join(output_dir_abs, "..", "federated_shards"))
    os.makedirs(output_dir_abs, exist_ok=True)

    demo_flag = ["--synthetic_demo"] if args.synthetic_demo else []

    if not args.skip_base:
        cmd_base = [
            sys.executable, "federated_ids_pattern_recognition-v2.py",
            "--dir_2017", dir_2017_abs,
            "--dir_2018", dir_2018_abs,
            "--partition_mode", "both",
            "--num_clients", str(args.num_clients_base),
            "--alphas", "1.0", "0.1",
            "--rounds", str(args.rounds),
            "--local_epochs", str(args.local_epochs),
            "--max_rows_per_file", str(args.max_rows_per_file),
            "--output_dir", output_dir_abs,
            *demo_flag,
        ]
        run_step("Experimento Base (Tabela Principal + Figura 1)", cmd_base, cwd=scripts_dir)

    if not args.skip_part1:
        cmd_p1 = [
            sys.executable, "generate_deep_analysis_plots.py",
            "--dir_2017", dir_2017_abs,
            "--dir_2018", dir_2018_abs,
            "--num_clients", str(args.num_clients_base),
            "--rounds", str(args.rounds),
            "--local_epochs", str(args.local_epochs),
            "--max_rows_per_file", str(args.max_rows_per_file),
            "--output_dir", output_dir_abs,
            *demo_flag,
        ]
        run_step("Parte 1 (Análise Profunda — Figuras 2 a 6 + Tabelas A e B)", cmd_p1, cwd=scripts_dir)

    if not args.skip_part2:
        cmd_p2 = [
            sys.executable, "fl_real_network_cluster.py",
            "--role", "cluster",
            "--dir_2017", dir_2017_abs,
            "--dir_2018", dir_2018_abs,
            "--shard_dir", shard_dir_abs,
            "--num_clients", str(args.num_clients_tcp),
            "--alpha", "0.1",
            "--rounds", str(args.rounds),
            "--local_epochs", str(args.local_epochs),
            "--mu_prox", "0.05",
            "--port", str(args.port),
            "--max_rows_per_file", str(min(args.max_rows_per_file, 30000)),
            "--output_dir", output_dir_abs,
            *demo_flag,
        ]
        run_step("Parte 2 (Cluster Cliente-Servidor TCP/IP — Figura 7 + Telemetria)", cmd_p2, cwd=scripts_dir)

    if not args.no_zip:
        zip_base = output_dir_abs.rstrip(os.sep)
        zip_path = shutil.make_archive(zip_base, "zip", output_dir_abs)
        print(f"\n[ZIP GERADO] Todos os resultados foram compactados em: {zip_path}")

    print("\n[SUCESSO TOTAL] Pipeline unificado concluído!")


if __name__ == "__main__":
    main()
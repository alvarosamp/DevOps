#!/usr/bin/env python3
"""
eda.py

Script de EDA (Exploratory Data Analysis) simples.

Funcionalidades:
- Carrega um dataset a partir de um CSV local (--dataset) ou de um dataset embutido do seaborn (--name).
- Gera estatísticas descritivas, informação de missing, correlações e gráficos básicos.
- Salva artefatos (CSV, imagens, relatório markdown) em um diretório de saída.

Exemplo:
  python eda.py --name titanic --output-dir artifacts

"""
from __future__ import annotations

import argparse
import datetime
import io
import os
import sys
from typing import Optional

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


def make_output_dir(base: str) -> str:
	ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
	out = os.path.join(base, ts)
	os.makedirs(out, exist_ok=True)
	return out


def load_dataset(path: Optional[str], name: str) -> pd.DataFrame:
	"""Carrega dataset de arquivo CSV (se path) ou de seaborn pelo nome."""
	if path:
		df = pd.read_csv(path)
		return df

	try:
		df = sns.load_dataset(name)
	except Exception as exc:  # seaborn pode falhar se o nome não existir
		raise RuntimeError(f"Falha ao carregar dataset '{name}' via seaborn: {exc}")
	return df


def save_info(df: pd.DataFrame, path: str) -> None:
	buf = io.StringIO()
	df.info(buf=buf)
	with open(path, "w", encoding="utf-8") as f:
		f.write(buf.getvalue())


def generate_plots(df: pd.DataFrame, outdir: str) -> None:
	num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
	cat_cols = df.select_dtypes(include=["category", object]).columns.tolist()

	# Histogramas e boxplots para colunas numéricas
	for col in num_cols:
		fig, ax = plt.subplots(figsize=(6, 4))
		df[col].dropna().hist(bins=30, ax=ax)
		ax.set_title(f"Histograma: {col}")
		ax.set_ylabel("contagem")
		fig.savefig(os.path.join(outdir, f"hist_{col}.png"), bbox_inches="tight")
		plt.close(fig)

		fig, ax = plt.subplots(figsize=(4, 4))
		df.boxplot(column=col, ax=ax)
		ax.set_title(f"Boxplot: {col}")
		fig.savefig(os.path.join(outdir, f"box_{col}.png"), bbox_inches="tight")
		plt.close(fig)

	# Countplots para categóricas (apenas as com cardinalidade razoável)
	for col in cat_cols:
		if df[col].nunique(dropna=False) <= 40:
			try:
				fig, ax = plt.subplots(figsize=(8, 4))
				sns.countplot(data=df, y=col, order=df[col].value_counts().index[:30], ax=ax)
				ax.set_title(f"Contagem: {col}")
				fig.savefig(os.path.join(outdir, f"count_{col}.png"), bbox_inches="tight")
				plt.close(fig)
			except Exception:
				# em caso de problemas com tipos mistos, ignore
				plt.close("all")

	# Heatmap de correlações se existirem colunas numéricas
	if len(num_cols) >= 2:
		corr = df[num_cols].corr()
		fig, ax = plt.subplots(figsize=(min(12, len(num_cols) * 0.7), min(10, len(num_cols) * 0.7)))
		sns.heatmap(corr, annot=True, fmt='.2f', cmap='coolwarm', ax=ax)
		ax.set_title("Matriz de Correlação")
		fig.savefig(os.path.join(outdir, "correlation_heatmap.png"), bbox_inches="tight")
		plt.close(fig)

	# Pairplot quando número de num_cols for pequeno
	if 2 <= len(num_cols) <= 6:
		try:
			sns.pairplot(df[num_cols].dropna())
			plt.savefig(os.path.join(outdir, "pairplot.png"), bbox_inches="tight")
			plt.close()
		except Exception:
			plt.close("all")


def generate_report(df: pd.DataFrame, outdir: str) -> None:
	# Salva alguns artefatos de dados
	df.head(100).to_csv(os.path.join(outdir, "head.csv"), index=False)
	df.describe(include='all').to_csv(os.path.join(outdir, "describe.csv"))
	missing = df.isnull().sum().rename("missing_count")
	missing = pd.concat([missing, (missing / len(df)).rename("missing_pct")], axis=1)
	missing.to_csv(os.path.join(outdir, "missing.csv"))

	num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
	if num_cols:
		corr = df[num_cols].corr()
		corr.to_csv(os.path.join(outdir, "correlations.csv"))

	# info text
	save_info(df, os.path.join(outdir, "info.txt"))

	# relatório simples em markdown
	rpt_path = os.path.join(outdir, "report.md")
	with open(rpt_path, "w", encoding="utf-8") as f:
		f.write(f"# Relatório EDA\n\n")
		f.write(f"Gerado em: {datetime.datetime.now().isoformat()}\n\n")
		f.write("## Sumário\n\n")
		f.write(f"Número de linhas: {len(df)}  ")
		f.write(f"Número de colunas: {len(df.columns)}\n\n")

		f.write("## Arquivos gerados\n\n")
		for name in sorted(os.listdir(outdir)):
			f.write(f"- {name}\n")


def run(dataset: Optional[str], name: str, output_dir: str, skip_plots: bool = False) -> str:
	outdir = make_output_dir(output_dir)

	print(f"Carregando dataset (path={dataset}, name={name})...")
	df = load_dataset(dataset, name)

	print(f"Gerando relatório em: {outdir}")
	generate_report(df, outdir)

	if not skip_plots:
		print("Gerando plots... (pode demorar um pouco)")
		generate_plots(df, outdir)

	print("Pronto. Artefatos salvos em:", outdir)
	return outdir


def parse_args():
	p = argparse.ArgumentParser(description="Simple EDA script")
	p.add_argument("--dataset", help="Caminho para CSV local", default=None)
	p.add_argument("--name", help="Nome de dataset do seaborn (usado se --dataset não for fornecido)", default="titanic")
	p.add_argument("--output-dir", help="Diretório base para salvar artefatos", default="artifacts")
	p.add_argument("--skip-plots", help="Pular geração de plots", action="store_true")
	return p.parse_args()


def main():
	args = parse_args()
	try:
		out = run(args.dataset, args.name, args.output_dir, skip_plots=args.skip_plots)
	except Exception as exc:
		print(f"Erro durante a execução: {exc}", file=sys.stderr)
		sys.exit(2)


if __name__ == "__main__":
	main()


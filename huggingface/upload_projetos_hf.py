#!/usr/bin/env python3
"""
Script para upload automático de projetos para Hugging Face
Autor: Demetrios Chiuratto Agourakis
Data: 5 de Março de 2025
"""

from huggingface_hub import HfApi, create_repo, upload_folder
import os
from pathlib import Path

def upload_project(project_name, project_path, repo_type="space", sdk="gradio", private=False):
    """
    Upload de projeto para Hugging Face
    
    Args:
        project_name: Nome do repositório (ex: "brainbert-eeg")
        project_path: Caminho local do projeto
        repo_type: "space", "model" ou "dataset"
        sdk: "gradio", "streamlit" ou "static" (para spaces)
        private: Se o repo é privado (default: False)
    """
    
    api = HfApi()
    
    # Pegar username
    user_info = api.whoami()
    username = user_info['name']
    
    # Nome completo do repo
    repo_id = f"{username}/{project_name}"
    
    print(f"\n{'='*60}")
    print(f"📦 UPLOAD: {repo_id}")
    print(f"{'='*60}")
    
    try:
        # 1. Criar repositório
        print(f"\n1️⃣ Criando repositório '{repo_id}'...")
        
        create_kwargs = {
            "repo_id": repo_id,
            "repo_type": repo_type,
            "private": private,
            "exist_ok": True,  # Não dar erro se já existe
        }
        
        if repo_type == "space":
            create_kwargs["space_sdk"] = sdk
            create_kwargs["space_hardware"] = "cpu-basic"  # Gratuito
        
        repo_url = create_repo(**create_kwargs)
        print(f"   ✅ Repositório criado/verificado: {repo_url}")
        
        # 2. Upload de arquivos
        print(f"\n2️⃣ Fazendo upload dos arquivos de '{project_path}'...")
        
        upload_result = upload_folder(
            folder_path=project_path,
            repo_id=repo_id,
            repo_type=repo_type,
            commit_message=f"Initial commit: {project_name}",
            ignore_patterns=[
                "*.pyc",
                "__pycache__",
                ".git",
                ".gitignore",
                "*.swp",
                "*.swo",
                ".DS_Store",
                "venv/",
                "env/",
                ".venv/",
            ],
        )
        
        print(f"   ✅ Upload completo!")
        
        # 3. URL final
        if repo_type == "space":
            final_url = f"https://huggingface.co/spaces/{repo_id}"
        elif repo_type == "model":
            final_url = f"https://huggingface.co/{repo_id}"
        else:
            final_url = f"https://huggingface.co/datasets/{repo_id}"
        
        print(f"\n🎉 SUCESSO!")
        print(f"   🔗 URL: {final_url}")
        print(f"   📊 Status: Público" if not private else f"   🔒 Status: Privado")
        
        if repo_type == "space":
            print(f"\n   ⏳ O Space pode levar 1-2 minutos para construir...")
            print(f"   💡 Acompanhe em: {final_url}")
        
        return final_url
        
    except Exception as e:
        print(f"\n❌ Erro no upload: {e}")
        print(f"\n💡 Dica: Se o repo já existe, tente deletar primeiro:")
        print(f"   https://huggingface.co/{repo_id}/settings")
        return None


def main():
    """Upload dos 3 projetos principais"""
    
    print("\n" + "="*60)
    print("🚀 UPLOAD AUTOMÁTICO - HUGGING FACE")
    print("="*60)
    
    # Caminho base
    base_path = Path(__file__).parent.absolute()
    
    # Projetos para upload
    projects = [
        {
            "name": "brainbert-eeg",
            "path": base_path / "brainbert-eeg",
            "description": "BrainBERT-EEG: Transformer for Brain Signals",
        },
        {
            "name": "kec-molecular",
            "path": base_path / "kec-molecular",
            "description": "KEC Molecular Encoder: Topology for Drug Discovery",
        },
        {
            "name": "heliobiology-dashboard",
            "path": base_path / "heliobiology-dashboard",
            "description": "Heliobiology Dashboard: Real-time Space Weather Health Prediction",
        },
    ]
    
    print("\n📋 PROJETOS PARA UPLOAD:")
    for i, proj in enumerate(projects, 1):
        status = "✅" if proj["path"].exists() else "❌"
        print(f"   {i}. {status} {proj['name']}")
        print(f"      {proj['description']}")
        print(f"      Path: {proj['path']}")
    
    print("\n" + "="*60)
    input("Pressione ENTER para começar o upload (ou Ctrl+C para cancelar)...")
    
    # Upload de cada projeto
    uploaded = []
    for i, proj in enumerate(projects, 1):
        if not proj["path"].exists():
            print(f"\n⚠️  Pulando '{proj['name']}' (diretório não encontrado)")
            continue
        
        print(f"\n{'='*60}")
        print(f"UPLOAD {i}/{len(projects)}")
        
        url = upload_project(
            project_name=proj["name"],
            project_path=str(proj["path"]),
            repo_type="space",
            sdk="gradio",
            private=False,
        )
        
        if url:
            uploaded.append({
                "name": proj["name"],
                "url": url,
            })
    
    # Resumo final
    print("\n" + "="*60)
    print("🎉 UPLOAD COMPLETO!")
    print("="*60)
    
    if uploaded:
        print(f"\n✅ {len(uploaded)} projetos publicados com sucesso:")
        for proj in uploaded:
            print(f"   • {proj['name']}")
            print(f"     {proj['url']}")
        
        print(f"\n📱 PRÓXIMOS PASSOS:")
        print(f"   1. Aguardar 1-2 minutos para os Spaces construirem")
        print(f"   2. Testar cada demo (clicar nos links acima)")
        print(f"   3. Postar no LinkedIn (template em POSTS_DIVULGACAO_HONESTOS.md)")
        print(f"   4. Compartilhar com sua rede")
        
        print(f"\n🔗 SEU PERFIL:")
        print(f"   https://huggingface.co/chiuratto-AIgourakis")
    else:
        print(f"\n⚠️  Nenhum projeto foi publicado.")
        print(f"   Verifique se os diretórios existem e tente novamente.")
    
    print("\n" + "="*60)


if __name__ == "__main__":
    main()


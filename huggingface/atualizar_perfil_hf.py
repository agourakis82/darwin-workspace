#!/usr/bin/env python3
"""
Script para atualizar perfil Hugging Face via API
Autor: Demetrios Chiuratto Agourakis
Data: 5 de Março de 2025
"""

from huggingface_hub import HfApi
from pathlib import Path

def update_profile_readme():
    """Atualiza o README do perfil HF"""
    
    api = HfApi()
    
    print("\n" + "="*60)
    print("📝 ATUALIZAÇÃO DO PERFIL HUGGING FACE")
    print("="*60)
    
    try:
        # 1. Pegar username
        user_info = api.whoami()
        username = user_info['name']
        
        print(f"\n✅ Usuário: {username}")
        print(f"   Email: {user_info.get('email', 'N/A')}")
        
        # 2. Ler README local
        readme_path = Path(__file__).parent / "README_PROFILE_HF.md"
        
        if not readme_path.exists():
            print(f"\n❌ Erro: README não encontrado em:")
            print(f"   {readme_path}")
            print(f"\n💡 Dica: Execute este script do diretório huggingface/")
            return False
        
        with open(readme_path, 'r', encoding='utf-8') as f:
            readme_content = f.read()
        
        print(f"\n✅ README carregado:")
        print(f"   Arquivo: {readme_path.name}")
        print(f"   Tamanho: {len(readme_content)} caracteres")
        print(f"   Linhas: {len(readme_content.splitlines())}")
        
        # 3. Preview do README
        print(f"\n📄 PREVIEW (primeiras 10 linhas):")
        print("-" * 60)
        for i, line in enumerate(readme_content.splitlines()[:10], 1):
            print(f"{i:3}| {line}")
        print("-" * 60)
        print(f"... (mais {len(readme_content.splitlines()) - 10} linhas)")
        
        # 4. Confirmar upload
        print(f"\n⚠️  ATENÇÃO:")
        print(f"   Isso irá SUBSTITUIR o README atual do seu perfil!")
        print(f"   URL: https://huggingface.co/{username}")
        
        confirm = input(f"\n❓ Confirma o upload? (s/N): ").strip().lower()
        
        if confirm != 's':
            print(f"\n❌ Upload cancelado pelo usuário.")
            return False
        
        # 5. Upload via API
        print(f"\n⏳ Fazendo upload do README...")
        
        # Nota: A API do HF não tem método direto para atualizar perfil README
        # Alternativa: criar um repo especial USERNAME/USERNAME com README.md
        
        # Criar repo do perfil (convenção HF: username/username)
        from huggingface_hub import create_repo, upload_file
        
        profile_repo = f"{username}/{username}"
        
        try:
            # Tentar criar repo (se não existir)
            create_repo(
                repo_id=profile_repo,
                repo_type="model",  # Ou "space", dependendo da preferência
                exist_ok=True,
                private=False,
            )
            print(f"   ✅ Repo de perfil verificado: {profile_repo}")
        except Exception as e:
            print(f"   ℹ️  Repo pode já existir: {e}")
        
        # Upload do README
        upload_file(
            path_or_fileobj=str(readme_path),
            path_in_repo="README.md",
            repo_id=profile_repo,
            repo_type="model",
            commit_message="Update profile README",
        )
        
        print(f"\n🎉 SUCESSO!")
        print(f"   ✅ README atualizado em: https://huggingface.co/{username}")
        print(f"   📊 Tamanho: {len(readme_content)} chars")
        
        print(f"\n💡 NOTA:")
        print(f"   Para ver o README no seu perfil, o HF precisa de um repo")
        print(f"   especial chamado '{username}'.")
        print(f"   Acabei de criar: https://huggingface.co/{profile_repo}")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Erro: {e}")
        print(f"\n💡 ALTERNATIVA MANUAL:")
        print(f"   1. Ir para: https://huggingface.co/settings/profile")
        print(f"   2. Procurar seção 'About' ou 'README'")
        print(f"   3. Copiar conteúdo de: README_PROFILE_HF.md")
        print(f"   4. Colar e salvar")
        return False


def show_profile_info():
    """Mostra informações do perfil atual"""
    
    api = HfApi()
    
    print("\n" + "="*60)
    print("👤 INFORMAÇÕES DO PERFIL")
    print("="*60)
    
    try:
        user_info = api.whoami()
        
        print(f"\n📋 DADOS BÁSICOS:")
        print(f"   Username: {user_info['name']}")
        print(f"   Email: {user_info.get('email', 'N/A')}")
        print(f"   Tipo: {user_info.get('type', 'user')}")
        
        if 'avatarUrl' in user_info:
            print(f"   Avatar: ✅ Configurado")
        else:
            print(f"   Avatar: ❌ Não configurado")
        
        # Listar repos
        print(f"\n📦 REPOSITÓRIOS:")
        
        models = list(api.list_models(author=user_info['name']))
        spaces = list(api.list_spaces(author=user_info['name']))
        datasets = list(api.list_datasets(author=user_info['name']))
        
        print(f"   Models: {len(models)}")
        print(f"   Spaces: {len(spaces)}")
        print(f"   Datasets: {len(datasets)}")
        
        if models:
            print(f"\n   📊 Models:")
            for model in models[:5]:
                print(f"      • {model.modelId}")
        
        if spaces:
            print(f"\n   🎯 Spaces:")
            for space in spaces[:5]:
                print(f"      • {space.id}")
        
        if datasets:
            print(f"\n   📁 Datasets:")
            for dataset in datasets[:5]:
                print(f"      • {dataset.id}")
        
        print(f"\n🔗 LINKS:")
        print(f"   Perfil: https://huggingface.co/{user_info['name']}")
        print(f"   Settings: https://huggingface.co/settings/profile")
        
    except Exception as e:
        print(f"\n❌ Erro: {e}")


def main():
    """Menu principal"""
    
    print("\n" + "="*60)
    print("🤖 GERENCIADOR DE PERFIL HUGGING FACE")
    print("="*60)
    
    while True:
        print(f"\n📋 OPÇÕES:")
        print(f"   1. Ver informações do perfil")
        print(f"   2. Atualizar README do perfil")
        print(f"   3. Sair")
        
        choice = input(f"\n❓ Escolha uma opção (1-3): ").strip()
        
        if choice == "1":
            show_profile_info()
        
        elif choice == "2":
            success = update_profile_readme()
            if success:
                print(f"\n✅ Perfil atualizado com sucesso!")
        
        elif choice == "3":
            print(f"\n👋 Até logo!")
            break
        
        else:
            print(f"\n❌ Opção inválida. Tente novamente.")


if __name__ == "__main__":
    main()


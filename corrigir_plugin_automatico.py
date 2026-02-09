#!/usr/bin/env python3
"""
Script para corrigir automaticamente o duat_sistema.py
Conecta o plugin ao PostgreSQL
"""

import sys
import os
import re

def corrigir_arquivo(caminho_arquivo):
    """Aplica as correções no arquivo duat_sistema.py"""
    
    print("="*70)
    print("SCRIPT DE CORREÇÃO - PLUGIN DUAT → POSTGRESQL")
    print("="*70)
    
    # Ler arquivo
    print(f"\n→ Lendo arquivo: {caminho_arquivo}")
    
    if not os.path.exists(caminho_arquivo):
        print(f"❌ ERRO: Arquivo não encontrado!")
        print(f"   Procurado em: {caminho_arquivo}")
        return False
    
    with open(caminho_arquivo, 'r', encoding='utf-8') as f:
        conteudo = f.read()
    
    print(f"✓ Arquivo lido ({len(conteudo)} caracteres)")
    
    # ══════════════════════════════════════════════════════════════════
    # CORREÇÃO 1: Adicionar import
    # ══════════════════════════════════════════════════════════════════
    
    print("\n→ Aplicando Correção 1: Import do db_config_qgis...")
    
    import_line = "from .db_config_qgis import DatabaseHelper, DatabaseConfig, GeoDataCache"
    
    if import_line in conteudo:
        print("  ⚠ Import já existe - pulando")
    else:
        # Procurar "import os" e adicionar após
        conteudo = re.sub(
            r'(import os\s*\n)',
            r'\1' + import_line + '\n',
            conteudo,
            count=1
        )
        print("  ✓ Import adicionado")
    
    # ══════════════════════════════════════════════════════════════════
    # CORREÇÃO 2: Substituir método inicializar_sistema
    # ══════════════════════════════════════════════════════════════════
    
    print("\n→ Aplicando Correção 2: Método inicializar_sistema()...")
    
    # Novo método
    novo_metodo = '''    def inicializar_sistema(self):
        """Conecta às camadas do PostgreSQL"""
        print("\\n" + "="*60)
        print("INICIALIZANDO SISTEMA DUAT - POSTGRESQL")
        print("="*60)
        
        try:
            # Testar conexão
            print("→ Testando conexão PostgreSQL...")
            success, message = DatabaseHelper.verificar_conexao()
            if not success:
                raise Exception(f"Erro de conexão: {message}")
            print(f"✓ {message}")
            
            # Carregar camadas
            print("\\n→ Carregando camadas do banco...")
            
            self.layer_parcelas = DatabaseHelper.carregar_camada_bd(
                'parcelas', geom_column='geom', nome_camada='Parcelas_DUAT'
            )
            
            self.layer_processos = DatabaseHelper.carregar_camada_bd(
                'processos_duat', geom_column=None, nome_camada='Processos_DUAT'
            )
            
            self.layer_titulares = DatabaseHelper.carregar_camada_bd(
                'titulares', geom_column=None, nome_camada='Titulares_DUAT'
            )
            
            self.layer_titularidade = DatabaseHelper.carregar_camada_bd(
                'titularidade', geom_column=None, nome_camada='Titularidade'
            )
            
            self.layer_fracoes = DatabaseHelper.carregar_camada_bd(
                'fracoes', geom_column=None, nome_camada='Frações'
            )
            
            self.layer_caracterizacao = DatabaseHelper.carregar_camada_bd(
                'caracterizacao_urbanistica', geom_column=None, nome_camada='Caracterização'
            )
            
            self.layer_anexos = None  # Não implementado ainda
            
            # Verificar
            if not all([
                self.layer_parcelas and self.layer_parcelas.isValid(),
                self.layer_processos and self.layer_processos.isValid(),
                self.layer_titulares and self.layer_titulares.isValid()
            ]):
                raise Exception("Erro ao carregar camadas")
            
            # Adicionar ao projeto
            QgsProject.instance().addMapLayer(self.layer_parcelas)
            QgsProject.instance().addMapLayer(self.layer_processos)
            QgsProject.instance().addMapLayer(self.layer_titulares)
            QgsProject.instance().addMapLayer(self.layer_titularidade)
            QgsProject.instance().addMapLayer(self.layer_fracoes)
            QgsProject.instance().addMapLayer(self.layer_caracterizacao)
            
            print(f"\\n✅ SISTEMA CONECTADO AO POSTGRESQL!")
            print(f"   • Parcelas: {self.layer_parcelas.featureCount()}")
            print(f"   • Titulares: {self.layer_titulares.featureCount()}")
            print(f"   • Processos: {self.layer_processos.featureCount()}")
            print("="*60 + "\\n")
            
        except Exception as e:
            raise Exception(f"Erro ao inicializar: {str(e)}")
        
        return self
'''
    
    # Encontrar e substituir o método antigo
    # Procura desde "def inicializar_sistema" até o próximo "def" ou fim da classe
    padrao = r'    def inicializar_sistema\(self\):.*?(?=\n    def |\nclass |\Z)'
    
    if re.search(padrao, conteudo, re.DOTALL):
        conteudo = re.sub(padrao, novo_metodo, conteudo, count=1, flags=re.DOTALL)
        print("  ✓ Método inicializar_sistema() substituído")
    else:
        print("  ⚠ Método inicializar_sistema() não encontrado")
        print("  (Isso pode ser normal se o arquivo já foi modificado)")
    
    # ══════════════════════════════════════════════════════════════════
    # Salvar arquivo corrigido
    # ══════════════════════════════════════════════════════════════════
    
    # Criar backup
    backup_path = caminho_arquivo + '.backup'
    print(f"\n→ Criando backup: {backup_path}")
    
    with open(backup_path, 'w', encoding='utf-8') as f:
        # Ler o arquivo original novamente para o backup
        with open(caminho_arquivo, 'r', encoding='utf-8') as f_orig:
            f.write(f_orig.read())
    
    print("  ✓ Backup criado")
    
    # Salvar arquivo corrigido
    print(f"\n→ Salvando arquivo corrigido...")
    
    with open(caminho_arquivo, 'w', encoding='utf-8') as f:
        f.write(conteudo)
    
    print("  ✓ Arquivo salvo")
    
    print("\n" + "="*70)
    print("✅ CORREÇÃO CONCLUÍDA COM SUCESSO!")
    print("="*70)
    print("\n📝 PRÓXIMOS PASSOS:")
    print("1. Feche o QGIS completamente")
    print("2. Abra o QGIS novamente")
    print("3. Ative o plugin (se não estiver ativo)")
    print("4. Clique em '🏠 Iniciar Sistema DUAT'")
    print("5. Verifique se aparece: 'SISTEMA CONECTADO AO POSTGRESQL!'")
    print("\n💾 Backup do arquivo original salvo em:")
    print(f"   {backup_path}")
    print("\n")
    
    return True


if __name__ == '__main__':
    # Caminho padrão do plugin
    import platform
    
    if platform.system() == 'Windows':
        usuario = os.environ.get('USERNAME', 'usuario')
        caminho_base = f"C:/Users/{usuario}/AppData/Roaming/QGIS/QGIS3/profiles/default/python/plugins"
    else:
        usuario = os.environ.get('USER', 'usuario')
        caminho_base = f"/home/{usuario}/.local/share/QGIS/QGIS3/profiles/default/python/plugins"
    
    caminho_plugin = os.path.join(caminho_base, "sistema_duat_completo")
    caminho_arquivo = os.path.join(caminho_plugin, "duat_sistema.py")
    
    print(f"\nProcurando plugin em: {caminho_arquivo}\n")
    
    # Permitir caminho customizado
    if len(sys.argv) > 1:
        caminho_arquivo = sys.argv[1]
    
    # Executar correção
    sucesso = corrigir_arquivo(caminho_arquivo)
    
    sys.exit(0 if sucesso else 1)

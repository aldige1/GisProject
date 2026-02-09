"""
Sistema DUAT - Plugin Principal  
Interface e gerenciamento do menu
"""

from qgis.PyQt.QtWidgets import QAction, QMessageBox
from qgis.PyQt.QtGui import QIcon
from qgis.core import QgsProject
import os

from .duat_sistema import GestorProcessosDUAT


class DUATPlugin:
    """Plugin principal do Sistema DUAT"""
    
    def __init__(self, iface):
        self.iface = iface
        self.plugin_dir = os.path.dirname(__file__)
        self.gestor = None
        self.actions = []
        self.menu = '&Sistema DUAT Completo'
        self.toolbar = self.iface.addToolBar('Sistema DUAT')
        self.toolbar.setObjectName('SistemaDUAT')
    
    def initGui(self):
        """Inicializa interface"""
        
        # Iniciar Sistema
        action_iniciar = QAction("🏠 Iniciar Sistema", self.iface.mainWindow())
        action_iniciar.triggered.connect(self.iniciar_sistema)
        self.toolbar.addAction(action_iniciar)
        self.iface.addPluginToMenu(self.menu, action_iniciar)
        self.actions.append(action_iniciar)
        
        # Listar Processos
        action_listar = QAction("📋 Listar Processos", self.iface.mainWindow())
        action_listar.triggered.connect(self.listar_processos)
        self.toolbar.addAction(action_listar)
        self.iface.addPluginToMenu(self.menu, action_listar)
        self.actions.append(action_listar)
        
        # Listar Titulares
        action_titulares = QAction("👥 Listar Titulares", self.iface.mainWindow())
        action_titulares.triggered.connect(self.listar_titulares)
        self.toolbar.addAction(action_titulares)
        self.iface.addPluginToMenu(self.menu, action_titulares)
        self.actions.append(action_titulares)
        
        # ⭐ NOVO: Editar Parcela Selecionada
        action_editar = QAction("✏️ Editar", self.iface.mainWindow())
        action_editar.triggered.connect(self.editar_parcela_selecionada)
        self.toolbar.addAction(action_editar)
        self.iface.addPluginToMenu(self.menu, action_editar)
        self.actions.append(action_editar)
        
        # Desativar
        action_desativar = QAction("⏸️ Desativar", self.iface.mainWindow())
        action_desativar.triggered.connect(self.desativar)
        self.toolbar.addAction(action_desativar)
        self.iface.addPluginToMenu(self.menu, action_desativar)
        self.actions.append(action_desativar)
        
        # Ajuda
        action_ajuda = QAction("❓ Ajuda", self.iface.mainWindow())
        action_ajuda.triggered.connect(self.mostrar_ajuda)
        self.iface.addPluginToMenu(self.menu, action_ajuda)
        self.actions.append(action_ajuda)
    
    def unload(self):
        for action in self.actions:
            self.iface.removePluginMenu(self.menu, action)
            self.iface.removeToolBarIcon(action)
        if self.gestor:
            self.gestor.desativar_interceptador()
        del self.toolbar
    
    def iniciar_sistema(self):
        try:
            if self.gestor and self.gestor.interceptador_ativo:
                QMessageBox.information(self.iface.mainWindow(), "Sistema DUAT", 
                    "✅ Sistema já está ativo!\n\n📍 Desenhe uma parcela.")
                return
            
            self.gestor = GestorProcessosDUAT()
            self.gestor.inicializar_sistema()
            self.gestor.ativar_interceptador()
            
            QMessageBox.information(self.iface.mainWindow(), "Sistema Ativado",
                "✅ Sistema DUAT ativado!\n\n7 camadas criadas:\n" +
                "• Parcelas_DUAT\n• Processos_DUAT\n• Titulares_DUAT\n" +
                "• Titularidade\n• Frações\n• Caracterização\n• Anexos\n\n" +
                "🎨 Desenhe uma parcela para começar!")
        except Exception as e:
            QMessageBox.critical(self.iface.mainWindow(), "Erro", f"❌ Erro: {str(e)}")
    
    def listar_processos(self):
        if not self.gestor:
            QMessageBox.warning(self.iface.mainWindow(), "Aviso", 
                "⚠️ Sistema não inicializado!\n\nClique em Iniciar primeiro.")
            return
        
        processos = list(self.gestor.layer_processos.getFeatures())
        if not processos:
            msg = "📋 Nenhum processo criado."
        else:
            msg = f"📋 PROCESSOS ({len(processos)})\n\n"
            for p in processos[:15]:
                # ⭐ CORRIGIDO: campo correto é 'fase_atual' não 'fase'
                numero = p['numero_processo'] if 'numero_processo' in p.fields().names() else 'S/N'
                fase = p['fase_atual'] if 'fase_atual' in p.fields().names() else 'N/A'
                msg += f"• {numero} - {fase}\n"
            if len(processos) > 15:
                msg += f"\n... e mais {len(processos)-15}"
        
        QMessageBox.information(self.iface.mainWindow(), "Processos", msg)
    
    def listar_titulares(self):
        if not self.gestor:
            QMessageBox.warning(self.iface.mainWindow(), "Aviso", "⚠️ Sistema não inicializado!")
            return
        
        titulares = list(self.gestor.layer_titulares.getFeatures())
        if not titulares:
            msg = "👥 Nenhum titular cadastrado."
        else:
            msg = f"👥 TITULARES ({len(titulares)})\n\n"
            for t in titulares[:15]:
                msg += f"• {t['nome_completo']}\n"
            if len(titulares) > 15:
                msg += f"\n... e mais {len(titulares)-15}"
        
        QMessageBox.information(self.iface.mainWindow(), "Titulares", msg)
    
    def editar_parcela_selecionada(self):
        """
        ⭐ Edita parcela selecionada abrindo formulário personalizado
        """
        if not self.gestor:
            QMessageBox.warning(self.iface.mainWindow(), "Aviso", 
                "⚠️ Sistema não inicializado!\n\nClique em Iniciar primeiro.")
            return
        
        if not self.gestor.layer_parcelas:
            QMessageBox.warning(self.iface.mainWindow(), "Aviso",
                "⚠️ Camada Parcelas não carregada!")
            return
        
        # Obter parcelas selecionadas
        parcelas_selecionadas = self.gestor.layer_parcelas.selectedFeatures()
        
        if not parcelas_selecionadas:
            QMessageBox.warning(self.iface.mainWindow(), "Aviso",
                "⚠️ Nenhuma parcela selecionada!\n\n" +
                "Selecione uma parcela no mapa primeiro.")
            return
        
        if len(parcelas_selecionadas) > 1:
            QMessageBox.warning(self.iface.mainWindow(), "Aviso",
                "⚠️ Múltiplas parcelas selecionadas!\n\n" +
                "Selecione apenas UMA parcela.")
            return
        
                # Pegar a parcela selecionada
        feature = parcelas_selecionadas[0]

        # ✅ No teu modelo (v4.1): Processos_DUAT liga à Parcela por id_parcela
        # Parcelas: id
        # Processos_DUAT: id_parcela (FK -> parcelas.id)
        try:
            parcela_id = feature['id']
        except Exception:
            # fallback: alguns providers usam attribute('id')
            parcela_id = feature.attribute('id')

        if parcela_id in (None, '', 0):
            QMessageBox.warning(self.iface.mainWindow(), "Aviso",
                                "⚠️ Não foi possível obter o ID da parcela selecionada.")
            return

        # Buscar processo activo relacionado (id_parcela = parcela_id)
        processo_encontrado = None
        for p in self.gestor.layer_processos.getFeatures():
            try:
                if p['id_parcela'] == parcela_id:
                    # se existir status_ativo, preferir o activo
                    if 'status_ativo' in [f.name() for f in self.gestor.layer_processos.fields()]:
                        if bool(p['status_ativo']) is True:
                            processo_encontrado = p
                            break
                    else:
                        processo_encontrado = p
                        break
            except Exception:
                continue

        if not processo_encontrado:
            QMessageBox.warning(
                self.iface.mainWindow(),
                "Aviso",
                (
                    f"⚠️ Não encontrei um processo DUAT associado à parcela ID {parcela_id}.\n\n"
                    "Dica: confirme se existe registo em 'processos_duat' com id_parcela = esta parcela."
                )
            )
            return

        # Chamar método de edição do gestor
        try:
            self.gestor.editar_parcela_existente(feature, processo_encontrado)
        except Exception as e:
            QMessageBox.critical(self.iface.mainWindow(), "Erro",
                f"❌ Erro ao abrir formulário:\n\n{str(e)}")
    
    def desativar(self):
        if not self.gestor or not self.gestor.interceptador_ativo:
            QMessageBox.information(self.iface.mainWindow(), "Info", "ℹ️ Já está desativado.")
            return
        self.gestor.desativar_interceptador()
        QMessageBox.information(self.iface.mainWindow(), "Desativado", 
            "⏸️ Sistema desativado.\n✅ Dados preservados.")
    
    def mostrar_ajuda(self):
        msg = """
🏢 SISTEMA DUAT COMPLETO

FUNCIONALIDADES:
1️⃣ Iniciar Sistema - Cria 7 camadas
2️⃣ Desenhar Parcela - Abre formulário
3️⃣ 6 Abas Completas - Todos os dados
4️⃣ Buscar/Criar Titulares
5️⃣ Validações Automáticas

ABAS:
📍 Parcela - Dados cadastrais
👤 Titularidade - Gestão titulares
🏗️ Caracterização - Uso + construção  
🏢 Frações - Se Horizontal
📎 Anexos - Upload documentos
📋 Processos - Histórico

💡 Interface 100% responsiva!
📞 Suporte: sigit@gov.mz
        """
        QMessageBox.information(self.iface.mainWindow(), "Ajuda", msg)
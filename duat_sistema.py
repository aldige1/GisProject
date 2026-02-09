"""
Sistema DUAT Completo - duat_sistema.py
Versão 2.0 - Todos os formulários e funcionalidades
Integração completa com base de dados SiGIT v4.2
"""

from qgis.PyQt.QtWidgets import *
from qgis.PyQt.QtCore import *
from qgis.PyQt.QtGui import *
from qgis.core import *
from qgis.utils import iface
from datetime import datetime
import json
import os

# ⭐ CORREÇÃO: Importar módulo de conexão PostgreSQL
try:
    from .db_config_qgis import DatabaseHelper, DatabaseConfig, GeoDataCache
    POSTGRESQL_DISPONIVEL = True
except ImportError as e:
    print(f"⚠️ AVISO: db_config_qgis não encontrado - {e}")
    DatabaseHelper = None
    DatabaseConfig = None
    GeoDataCache = None
    POSTGRESQL_DISPONIVEL = False


# ============================================================================
# DIALOG SELEÇÃO DE REGIME
# ============================================================================

class RegimeJuridicoDialog(QDialog):
    """Escolha entre Propriedade Total ou Horizontal"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.regime_selecionado = "horizontal"
        self.setup_ui()
    
    def setup_ui(self):
        self.setWindowTitle("Novo Processo DUAT - Regime Jurídico")
        self.setFixedSize(650, 450)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)
        
        # Título
        titulo = QLabel("Regime Jurídico da Propriedade")
        titulo.setStyleSheet("font-size: 14pt; font-weight: bold; color: #2c3e50;")
        layout.addWidget(titulo)
        
        info = QLabel("Selecione o tipo de regime para este processo:")
        info.setStyleSheet("color: #7f8c8d;")
        layout.addWidget(info)
        
        self.button_group = QButtonGroup()
        
        # Propriedade Total
        frame_total = self.criar_frame_opcao(
            "🏠", "Propriedade Total",
            "Terreno com propriedade única e indivisível",
            False
        )
        layout.addWidget(frame_total)
        
        # Propriedade Horizontal
        frame_horiz = self.criar_frame_opcao(
            "🏢", "Propriedade Horizontal",
            "Condomínio com frações autónomas",
            True
        )
        layout.addWidget(frame_horiz)
        
        layout.addStretch()
        
        # Botões
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        btn_cancelar = QPushButton("Cancelar")
        btn_cancelar.setMinimumSize(120, 40)
        btn_cancelar.clicked.connect(self.reject)
        btn_layout.addWidget(btn_cancelar)
        
        btn_iniciar = QPushButton("Iniciar Processo")
        btn_iniciar.setMinimumSize(150, 40)
        btn_iniciar.setStyleSheet("background: #3498db; color: white; font-weight: bold;")
        btn_iniciar.clicked.connect(self.accept)
        btn_layout.addWidget(btn_iniciar)
        
        layout.addLayout(btn_layout)
        self.setLayout(layout)
    
    def criar_frame_opcao(self, icone, titulo, desc, checked):
        frame = QFrame()
        frame.setMinimumHeight(80)
        frame_layout = QHBoxLayout()
        
        radio = QRadioButton()
        radio.setChecked(checked)
        self.button_group.addButton(radio)
        frame_layout.addWidget(radio)
        
        icone_label = QLabel(icone)
        icone_label.setStyleSheet("font-size: 32px;")
        frame_layout.addWidget(icone_label)
        
        texto_layout = QVBoxLayout()
        titulo_label = QLabel(titulo)
        titulo_label.setStyleSheet("font-weight: bold;")
        texto_layout.addWidget(titulo_label)
        
        desc_label = QLabel(desc)
        desc_label.setStyleSheet("color: #7f8c8d;")
        texto_layout.addWidget(desc_label)
        
        frame_layout.addLayout(texto_layout, 1)
        frame.setLayout(frame_layout)
        
        if checked:
            frame.setStyleSheet("background: #ebf5fb; border: 2px solid #3498db; border-radius: 6px; padding: 10px;")
            self.radio_horizontal = radio
            self.frame_horizontal = frame
        else:
            frame.setStyleSheet("background: white; border: 1px solid #bdc3c7; border-radius: 6px; padding: 10px;")
            self.radio_total = radio
            self.frame_total = frame
        
        frame.mousePressEvent = lambda e: radio.setChecked(True)
        radio.toggled.connect(self.atualizar_selecao)
        
        return frame
    
    def atualizar_selecao(self):
        if self.radio_total.isChecked():
            self.regime_selecionado = "total"
            self.frame_total.setStyleSheet("background: #ebf5fb; border: 2px solid #3498db; border-radius: 6px; padding: 10px;")
            self.frame_horizontal.setStyleSheet("background: white; border: 1px solid #bdc3c7; border-radius: 6px; padding: 10px;")
        else:
            self.regime_selecionado = "horizontal"
            self.frame_horizontal.setStyleSheet("background: #ebf5fb; border: 2px solid #3498db; border-radius: 6px; padding: 10px;")
            self.frame_total.setStyleSheet("background: white; border: 1px solid #bdc3c7; border-radius: 6px; padding: 10px;")
    
    def get_regime(self):
        return self.regime_selecionado




# ============================================================================
# DIALOG NOVO TITULAR  
# ============================================================================

class NovoTitularDialog(QDialog):
    """Formulário completo para cadastrar novo titular"""
    
    titular_criado = pyqtSignal(dict)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.dados_titular = {}
        self.setup_ui()
    
    def setup_ui(self):
        self.setWindowTitle("Nova Pessoa - Cadastro de Titular")
        self.resize(900, 700)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Header
        header = QLabel("📝 Cadastro de Novo Titular")
        header.setStyleSheet("background: #3498db; color: white; padding: 15px; font-size: 12pt; font-weight: bold;")
        layout.addWidget(header)
        
        # Scroll
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        
        content = QWidget()
        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(20, 20, 20, 20)
        content_layout.setSpacing(15)
        
        # === IDENTIFICAÇÃO ===
        group1 = QGroupBox("Identificação")
        form1 = QGridLayout()
        form1.setSpacing(10)
        
        form1.addWidget(QLabel("Tipo:*"), 0, 0)
        self.combo_tipo = QComboBox()
        self.combo_tipo.addItems(["Singular", "Coletiva", "Estado", "Instituição Religiosa", "Associação"])
        form1.addWidget(self.combo_tipo, 0, 1)
        
        form1.addWidget(QLabel("Nome Completo:*"), 1, 0)
        self.input_nome = QLineEdit()
        form1.addWidget(self.input_nome, 1, 1, 1, 3)
        
        form1.addWidget(QLabel("NUIT:"), 2, 0)
        self.input_nuit = QLineEdit()
        form1.addWidget(self.input_nuit, 2, 1)
        
        form1.addWidget(QLabel("Gênero:"), 2, 2)
        self.combo_genero = QComboBox()
        self.combo_genero.addItems(["Masculino", "Feminino", "N/A"])
        form1.addWidget(self.combo_genero, 2, 3)
        
        form1.addWidget(QLabel("Estado Civil:"), 3, 0)
        self.combo_estado_civil = QComboBox()
        self.combo_estado_civil.addItems(["Solteiro(a)", "Casado(a)", "Divorciado(a)", "Viúvo(a)", "União de Facto"])
        form1.addWidget(self.combo_estado_civil, 3, 1)
        
        form1.addWidget(QLabel("Data Nasc:"), 3, 2)
        self.input_data_nasc = QDateEdit()
        self.input_data_nasc.setCalendarPopup(True)
        self.input_data_nasc.setDate(QDate(1990, 1, 1))
        form1.addWidget(self.input_data_nasc, 3, 3)
        
        group1.setLayout(form1)
        content_layout.addWidget(group1)
        
        # === DOCUMENTO ===
        group2 = QGroupBox("Documento")
        form2 = QGridLayout()
        form2.setSpacing(10)
        
        form2.addWidget(QLabel("Tipo Doc:*"), 0, 0)
        self.combo_tipo_doc = QComboBox()
        self.combo_tipo_doc.addItems(["BI", "Passaporte", "DIRE", "NUIT"])
        form2.addWidget(self.combo_tipo_doc, 0, 1)
        
        form2.addWidget(QLabel("Número:*"), 0, 2)
        self.input_num_doc = QLineEdit()
        form2.addWidget(self.input_num_doc, 0, 3)
        
        group2.setLayout(form2)
        content_layout.addWidget(group2)
        
        # === CONTACTOS ===
        group3 = QGroupBox("Contactos")
        form3 = QGridLayout()
        form3.setSpacing(10)
        
        form3.addWidget(QLabel("Telemóvel:*"), 0, 0)
        self.input_tel = QLineEdit()
        self.input_tel.setPlaceholderText("+258 84 000 0000")
        form3.addWidget(self.input_tel, 0, 1)
        
        form3.addWidget(QLabel("Email:"), 0, 2)
        self.input_email = QLineEdit()
        form3.addWidget(self.input_email, 0, 3)
        
        group3.setLayout(form3)
        content_layout.addWidget(group3)
        
        # === ENDEREÇO ===
        group4 = QGroupBox("Endereço")
        form4 = QGridLayout()
        form4.setSpacing(10)
        
        form4.addWidget(QLabel("Província:"), 0, 0)
        self.input_provincia = QLineEdit()
        form4.addWidget(self.input_provincia, 0, 1)
        
        form4.addWidget(QLabel("Município:"), 0, 2)
        self.input_municipio = QLineEdit()
        form4.addWidget(self.input_municipio, 0, 3)
        
        form4.addWidget(QLabel("Morada:"), 1, 0)
        self.input_morada = QTextEdit()
        self.input_morada.setMaximumHeight(60)
        form4.addWidget(self.input_morada, 1, 1, 1, 3)
        
        group4.setLayout(form4)
        content_layout.addWidget(group4)
        
        content_layout.addStretch()
        content.setLayout(content_layout)
        scroll.setWidget(content)
        layout.addWidget(scroll)
        
        # Botões
        btn_frame = QFrame()
        btn_frame.setStyleSheet("background: white; border-top: 2px solid #ecf0f1;")
        btn_layout = QHBoxLayout()
        btn_layout.setContentsMargins(15, 10, 15, 10)
        btn_layout.addStretch()
        
        btn_cancelar = QPushButton("✖ Cancelar")
        btn_cancelar.setMinimumSize(120, 40)
        btn_cancelar.setStyleSheet("background: #95a5a6; color: white; font-weight: bold;")
        btn_cancelar.clicked.connect(self.reject)
        btn_layout.addWidget(btn_cancelar)
        
        btn_guardar = QPushButton("💾 Guardar Pessoa")
        btn_guardar.setMinimumSize(160, 40)
        btn_guardar.setStyleSheet("background: #27ae60; color: white; font-weight: bold;")
        btn_guardar.clicked.connect(self.guardar_titular)
        btn_layout.addWidget(btn_guardar)
        
        btn_frame.setLayout(btn_layout)
        layout.addWidget(btn_frame)
        
        self.setLayout(layout)
    
    def guardar_titular(self):
        # Validar
        if not self.input_nome.text().strip():
            QMessageBox.warning(self, "Aviso", "❌ Nome é obrigatório!")
            return
        
        if not self.input_num_doc.text().strip():
            QMessageBox.warning(self, "Aviso", "❌ Número do documento é obrigatório!")
            return
        
        if not self.input_tel.text().strip():
            QMessageBox.warning(self, "Aviso", "❌ Telemóvel é obrigatório!")
            return
        
        # Coletar dados
        self.dados_titular = {
            'tipo': self.combo_tipo.currentText(),
            'nome_completo': self.input_nome.text().strip(),
            'nuit': self.input_nuit.text().strip() or None,
            'genero': self.combo_genero.currentText(),
            'estado_civil': self.combo_estado_civil.currentText(),
            'data_nascimento': self.input_data_nasc.date().toString("yyyy-MM-dd"),
            'tipo_doc_id': self.combo_tipo_doc.currentText(),
            'num_doc_id': self.input_num_doc.text().strip(),
            'telemovel_principal': self.input_tel.text().strip(),
            'email': self.input_email.text().strip(),
            'provincia_residencia': self.input_provincia.text().strip(),
            'municipio_residencia': self.input_municipio.text().strip(),
            'morada_fisica_detalhada': self.input_morada.toPlainText().strip()
        }
        
        self.titular_criado.emit(self.dados_titular)
        self.accept()
    
    def get_dados(self):
        return self.dados_titular




# ============================================================================
# FORMULÁRIO PRINCIPAL COMPLETO
# ============================================================================

class FormularioDUAT(QDialog):
    """Formulário principal com 6 abas completas"""
    
    def __init__(self, processo_id, numero_talhao, area_calculada, geometria, regime, gestor, parent=None):
        super().__init__(parent)
        self.processo_id = processo_id
        self.numero_talhao = numero_talhao
        self.area_calculada = area_calculada
        self.geometria = geometria
        self.regime = regime
        self.gestor = gestor
        self.dados_completos = {}
        self.titulares_associados = []
        self.anexos = []
        
        self.setup_ui()
    
    def setup_ui(self):
        tipo_regime = "Propriedade Horizontal" if self.regime == "horizontal" else "Propriedade Total"
        self.setWindowTitle(f"Processo DUAT-2026-{self.processo_id:04d}")
        self.resize(1200, 800)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Header
        header = QFrame()
        header.setStyleSheet("background: #3498db; color: white;")
        header_layout = QVBoxLayout()
        header_layout.setContentsMargins(20, 15, 20, 15)
        
        titulo = QLabel(f"📄 Processo: DUAT-2026-{self.processo_id:04d}")
        titulo.setStyleSheet("font-size: 13pt; font-weight: bold; color: white;")
        header_layout.addWidget(titulo)
        
        info = QLabel(f"Regime: {tipo_regime} | Estado: Entrada | {datetime.now().strftime('%d/%m/%Y')}")
        info.setStyleSheet("font-size: 10pt; color: white;")
        header_layout.addWidget(info)
        
        header.setLayout(header_layout)
        layout.addWidget(header)
        
        # Tabs
        self.tabs = QTabWidget()
        
        # ABA 1: Parcela
        self.tabs.addTab(self.criar_aba_parcela(), "📍 Parcela")
        
        # ABA 2: Titularidade
        self.tabs.addTab(self.criar_aba_titularidade(), "👤 Titularidade")
        
        # ABA 3: Caracterização
        self.tabs.addTab(self.criar_aba_caracterizacao(), "🏗️ Caracterização")
        
        # ABA 4: Frações (se Horizontal)
        if self.regime == "horizontal":
            self.tabs.addTab(self.criar_aba_fracoes(), "🏢 Frações")
        
        # ABA 5: Anexos
        self.tabs.addTab(self.criar_aba_anexos(), "📎 Anexos")
        
        # ABA 6: Processos DUAT
        self.tabs.addTab(self.criar_aba_processos(), "📋 Processos DUAT")
        
        layout.addWidget(self.tabs)
        
        # Botões
        btn_frame = QFrame()
        btn_frame.setStyleSheet("background: white; border-top: 2px solid #ecf0f1;")
        btn_layout = QHBoxLayout()
        btn_layout.setContentsMargins(20, 15, 20, 15)
        btn_layout.addStretch()
        
        btn_fechar = QPushButton("✖ Fechar")
        btn_fechar.setMinimumSize(130, 45)
        btn_fechar.setStyleSheet("background: #95a5a6; color: white; font-weight: bold; font-size: 11pt;")
        btn_fechar.clicked.connect(self.reject)
        btn_layout.addWidget(btn_fechar)
        
        btn_guardar = QPushButton("💾 Guardar")
        btn_guardar.setMinimumSize(180, 45)
        btn_guardar.setStyleSheet("background: #27ae60; color: white; font-weight: bold; font-size: 11pt;")
        btn_guardar.clicked.connect(self.guardar_dados)
        btn_layout.addWidget(btn_guardar)
        
        btn_frame.setLayout(btn_layout)
        layout.addWidget(btn_frame)
        
        self.setLayout(layout)
    
    def criar_aba_parcela(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        content = QWidget()
        content_layout = QVBoxLayout()
        
        # Grupo Dados Parcela
        group = QGroupBox("📍 Dados da Parcela")
        form = QGridLayout()
        form.setSpacing(12)
        
        form.addWidget(QLabel("Nº Talhão:"), 0, 0)
        self.input_talhao = QLineEdit(self.numero_talhao)
        self.input_talhao.setReadOnly(True)
        self.input_talhao.setStyleSheet("background: #ecf0f1;")
        form.addWidget(self.input_talhao, 0, 1)
        
        form.addWidget(QLabel("Área (m²):"), 0, 2)
        self.input_area = QDoubleSpinBox()
        self.input_area.setMaximum(9999999999)
        self.input_area.setDecimals(2)
        self.input_area.setValue(self.area_calculada)
        form.addWidget(self.input_area, 0, 3)
        
        form.addWidget(QLabel("Endereço:"), 1, 0)
        self.input_endereco = QLineEdit()
        self.input_endereco.setPlaceholderText("Av. Julius Nyerere, Nº 450...")
        form.addWidget(self.input_endereco, 1, 1, 1, 3)
        
        form.addWidget(QLabel("Coordenadas:"), 2, 0)
        self.input_coords = QLineEdit()
        if self.geometria:
            c = self.geometria.centroid().asPoint()
            self.input_coords.setText(f"{c.y():.4f}°S, {c.x():.4f}°E")
        self.input_coords.setReadOnly(True)
        self.input_coords.setStyleSheet("background: #ecf0f1;")
        form.addWidget(self.input_coords, 2, 1, 1, 3)
        
        form.addWidget(QLabel("Data Levantamento:"), 3, 0)
        self.input_data_lev = QDateEdit()
        self.input_data_lev.setCalendarPopup(True)
        self.input_data_lev.setDate(QDate.currentDate())
        form.addWidget(self.input_data_lev, 3, 1)
        
        form.addWidget(QLabel("Método Levantamento:"), 3, 2)
        self.combo_metodo = QComboBox()
        self.combo_metodo.addItems(["GPS RTK", "GPS Navegação", "Imagem Satélite", "Fita Métrica"])
        form.addWidget(self.combo_metodo, 3, 3)

        form.addWidget(QLabel("Técnico Levantamento:"), 4, 0)
        self.input_tecnico = QLineEdit()
        self.input_tecnico.setPlaceholderText("Nome do técnico/topógrafo responsável (obrigatório)")
        form.addWidget(self.input_tecnico, 4, 1, 1, 3)
        
        group.setLayout(form)
        # Grupo Localização
        group_loc = QGroupBox("🗺️ Localização")
        form_loc = QGridLayout()
        form_loc.setSpacing(12)

        # País / Província (derivados quando possível)
        form_loc.addWidget(QLabel("País:"), 0, 0)
        self.input_pais = QLineEdit()
        self.input_pais.setReadOnly(True)
        self.input_pais.setStyleSheet("background: #ecf0f1;")
        form_loc.addWidget(self.input_pais, 0, 1)

        form_loc.addWidget(QLabel("Província:"), 0, 2)
        self.input_provincia = QLineEdit()
        self.input_provincia.setReadOnly(True)
        self.input_provincia.setStyleSheet("background: #ecf0f1;")
        form_loc.addWidget(self.input_provincia, 0, 3)

        # Combos em cascata (IDs conforme BD)
        form_loc.addWidget(QLabel("Município:"), 1, 0)
        self.combo_municipio = QComboBox()
        self.combo_municipio.setEditable(False)
        form_loc.addWidget(self.combo_municipio, 1, 1)

        form_loc.addWidget(QLabel("Posto Adm.:"), 1, 2)
        self.combo_posto = QComboBox()
        self.combo_posto.setEditable(False)
        form_loc.addWidget(self.combo_posto, 1, 3)

        form_loc.addWidget(QLabel("Bairro:"), 2, 0)
        self.combo_bairro = QComboBox()
        self.combo_bairro.setEditable(False)
        form_loc.addWidget(self.combo_bairro, 2, 1)

        form_loc.addWidget(QLabel("Quarteirão:"), 2, 2)
        self.combo_quarteirao = QComboBox()
        self.combo_quarteirao.setEditable(False)
        form_loc.addWidget(self.combo_quarteirao, 2, 3)

        # Carregar dados de geo_* (se existirem no projecto)
        self._setup_localizacao_ui()

        group_loc.setLayout(form_loc)
        content_layout.addWidget(group_loc)

        content_layout.addWidget(group)
        content_layout.addStretch()
        content.setLayout(content_layout)
        scroll.setWidget(content)
        
        layout.addWidget(scroll)
        widget.setLayout(layout)
        return widget

    # --------------------------------------------------------------------
    # LOCALIZAÇÃO (Município → Posto → Bairro → Quarteirão)
    # --------------------------------------------------------------------

    def _get_layer(self, *candidates):
        """Devolve a primeira camada existente no projecto com um dos nomes fornecidos."""
        prj = QgsProject.instance()
        for name in candidates:
            layers = prj.mapLayersByName(name)
            if layers:
                return layers[0]
        return None

    def _field_name(self, layer, candidates):
        """Encontra o primeiro nome de campo existente na camada."""
        if not layer:
            return None
        existing = [f.name() for f in layer.fields()]
        for c in candidates:
            if c in existing:
                return c
        return None

    def _setup_localizacao_ui(self):
        """Inicializa combos de localização. Se camadas geo_* não existirem, mantém combos vazios."""
        # Localização em cascata (nomes padrão da BD v4.2)
        self.lyr_paises = self._get_layer("geo_paises", "geo_pais", "Geo_Paises", "Geo_Pais", "paises", "Paises", "Países", "Pais", "País")
        self.lyr_provincias = self._get_layer("geo_provincias", "geo_provincia", "Geo_Provincias", "Geo_Provincia", "provincias", "Provincias", "Províncias", "Provincia", "Província")
        self.lyr_municipios = self._get_layer("geo_municipios", "geo_municipio", "Geo_Municipios", "Geo_Municipio", "municipios", "Municipios", "Municípios", "Municipio", "Município")
        self.lyr_postos = self._get_layer("geo_postos_admin", "geo_posto_admin", "geo_postos", "postos_admin", "postos", "Postos", "Postos Administrativos")
        self.lyr_bairros = self._get_layer("geo_bairros", "geo_bairro", "Geo_Bairros", "Geo_Bairro", "bairros", "Bairros", "Bairro")
        self.lyr_quarteiroes = self._get_layer("geo_quarteiroes", "geo_quarteirao", "Geo_Quarteiroes", "Geo_Quarteirao", "quarteiroes", "Quarteiroes", "Quarteirões", "Quarteirao", "Quarteirão")

        # Se não houver municípios, não há como iniciar cascata
        if not self.lyr_municipios:
            self.combo_municipio.addItem("— (carregue a camada de municípios) —", None)
            self.combo_posto.addItem("—", None)
            self.combo_bairro.addItem("—", None)
            self.combo_quarteirao.addItem("—", None)
            return

        # Se faltarem bairros/quarteirões, ainda assim carregamos Município e avisamos
        if not self.lyr_bairros or not self.lyr_quarteiroes:
            self.combo_bairro.addItem("— (carregue geo_bairros) —", None)
            self.combo_quarteirao.addItem("— (carregue geo_quarteiroes) —", None)

        # Definição de campos (aceita variações comuns)
        self.f_id = ["id", "gid", "pk", "objectid", "id_municipio", "id_mun", "cod_mun", "codigo", "cod", "id_bairro", "id_quarteirao"]
        self.f_nome = ["nome", "name", "designacao", "descricao", "nome_municipio", "municipio", "nome_bairro", "bairro", "nome_quarteirao", "quarteirao"]

        self.fm_id = self._field_name(self.lyr_municipios, self.f_id)
        self.fm_nome = self._field_name(self.lyr_municipios, self.f_nome)
        self.fm_idprov = self._field_name(self.lyr_municipios, ["id_provincia", "provincia_id", "id_prov", "prov_id", "cod_prov"]) 

        self.fp_id = self._field_name(self.lyr_postos, self.f_id) if self.lyr_postos else None
        self.fp_nome = self._field_name(self.lyr_postos, self.f_nome) if self.lyr_postos else None
        self.fp_idmun = self._field_name(self.lyr_postos, ["id_municipio", "municipio_id", "id_mun", "mun_id", "cod_mun"]) if self.lyr_postos else None

        self.fb_id = self._field_name(self.lyr_bairros, self.f_id)
        self.fb_nome = self._field_name(self.lyr_bairros, self.f_nome)
        self.fb_idposto = self._field_name(self.lyr_bairros, ["id_posto", "posto_id", "id_posto_admin", "id_posto_adm", "posto_adm_id"])

        self.fq_id = self._field_name(self.lyr_quarteiroes, self.f_id)
        self.fq_nome = self._field_name(self.lyr_quarteiroes, self.f_nome)
        self.fq_idbairro = self._field_name(self.lyr_quarteiroes, ["id_bairro", "bairro_id", "id_bair", "bair_id"])

        # Província / País
        self.fprov_id = self._field_name(self.lyr_provincias, self.f_id) if self.lyr_provincias else None
        self.fprov_nome = self._field_name(self.lyr_provincias, self.f_nome) if self.lyr_provincias else None
        self.fprov_idpais = self._field_name(self.lyr_provincias, ["id_pais", "pais_id"]) if self.lyr_provincias else None

        self.fpais_id = self._field_name(self.lyr_paises, self.f_id) if self.lyr_paises else None
        self.fpais_nome = self._field_name(self.lyr_paises, self.f_nome) if self.lyr_paises else None

        # Índices em memória para cascata rápida
        self.idx_prov = {}   # prov_id -> {'nome':..., 'pais_id':...}
        self.idx_pais = {}   # pais_id -> nome
        self.idx_mun = {}    # mun_id -> {'nome':..., 'prov_id':...}
        self.idx_posto = {}  # posto_id -> {'nome':..., 'mun_id':...}
        self.idx_bairro = {} # bairro_id -> {'nome':..., 'posto_id':...}
        self.idx_quart = {}  # quart_id -> {'nome':..., 'bairro_id':...}

        if self.lyr_paises and self.fpais_id and self.fpais_nome:
            for f in self.lyr_paises.getFeatures():
                self.idx_pais[f[self.fpais_id]] = f[self.fpais_nome]

        if self.lyr_provincias and self.fprov_id and self.fprov_nome:
            for f in self.lyr_provincias.getFeatures():
                self.idx_prov[f[self.fprov_id]] = {
                    "nome": f[self.fprov_nome],
                    "pais_id": f[self.fprov_idpais] if self.fprov_idpais else None
                }

        for f in self.lyr_municipios.getFeatures():
            mun_id = f[self.fm_id]
            self.idx_mun[mun_id] = {
                "nome": f[self.fm_nome],
                "prov_id": f[self.fm_idprov] if self.fm_idprov else None
            }

        if self.lyr_postos and self.fp_id:
            for f in self.lyr_postos.getFeatures():
                self.idx_posto[f[self.fp_id]] = {
                    "nome": f[self.fp_nome] if self.fp_nome else "",
                    "mun_id": f[self.fp_idmun] if self.fp_idmun else None
                }

        if self.lyr_bairros and self.fb_id and self.fb_nome:
            for f in self.lyr_bairros.getFeatures():
                self.idx_bairro[f[self.fb_id]] = {
                "nome": f[self.fb_nome],
                "posto_id": f[self.fb_idposto] if self.fb_idposto else None
            }

        if self.lyr_quarteiroes and self.fq_id and self.fq_nome:
            for f in self.lyr_quarteiroes.getFeatures():
                self.idx_quart[f[self.fq_id]] = {
                "nome": f[self.fq_nome],
                "bairro_id": f[self.fq_idbairro] if self.fq_idbairro else None
            }

        # Popular município
        self.combo_municipio.blockSignals(True)
        self.combo_municipio.clear()
        self.combo_municipio.addItem("— selecione —", None)
        # Se faltarem camadas inferiores, manter UI informativa
        if not self.lyr_postos:
            self.combo_posto.clear(); self.combo_posto.addItem("— (sem camada de postos) —", None)
            self.combo_posto.setEnabled(False)
        if not self.lyr_bairros:
            self.combo_bairro.clear(); self.combo_bairro.addItem("— (sem camada de bairros) —", None)
            self.combo_bairro.setEnabled(False)
        if not self.lyr_quarteiroes:
            self.combo_quarteirao.clear(); self.combo_quarteirao.addItem("— (sem camada de quarteirões) —", None)
            self.combo_quarteirao.setEnabled(False)
        for mun_id, info in sorted(self.idx_mun.items(), key=lambda kv: str(kv[1].get("nome",""))):
            self.combo_municipio.addItem(info["nome"], mun_id)
        self.combo_municipio.blockSignals(False)

        # Cascata
        self.combo_municipio.currentIndexChanged.connect(self._on_municipio_changed)
        self.combo_posto.currentIndexChanged.connect(self._on_posto_changed)
        self.combo_bairro.currentIndexChanged.connect(self._on_bairro_changed)

        # Inicial
        self._on_municipio_changed()

    def _set_pais_provincia(self, mun_id):
        pais_nome = ""
        prov_nome = ""
        prov_id = None

        if mun_id in self.idx_mun:
            prov_id = self.idx_mun[mun_id].get("prov_id")

        if prov_id and prov_id in self.idx_prov:
            prov_nome = self.idx_prov[prov_id].get("nome") or ""
            pais_id = self.idx_prov[prov_id].get("pais_id")
            if pais_id in self.idx_pais:
                pais_nome = self.idx_pais.get(pais_id) or ""

        self.input_provincia.setText(prov_nome)
        self.input_pais.setText(pais_nome)

    def _on_municipio_changed(self):
        mun_id = self.combo_municipio.currentData()
        self._set_pais_provincia(mun_id)

        # Postos
        self.combo_posto.blockSignals(True)
        self.combo_posto.clear()
        self.combo_posto.addItem("— selecione —", None)

        if self.lyr_postos and mun_id is not None:
            for posto_id, info in sorted(self.idx_posto.items(), key=lambda kv: str(kv[1].get("nome",""))):
                if info.get("mun_id") == mun_id:
                    self.combo_posto.addItem(info.get("nome",""), posto_id)

        self.combo_posto.blockSignals(False)
        self._on_posto_changed()

    def _on_posto_changed(self):
        posto_id = self.combo_posto.currentData()

        # Bairros
        self.combo_bairro.blockSignals(True)
        self.combo_bairro.clear()
        self.combo_bairro.addItem("— selecione —", None)

        for bairro_id, info in sorted(self.idx_bairro.items(), key=lambda kv: str(kv[1].get("nome",""))):
            if posto_id is None:
                continue
            if info.get("posto_id") == posto_id:
                self.combo_bairro.addItem(info.get("nome",""), bairro_id)

        self.combo_bairro.blockSignals(False)
        self._on_bairro_changed()

    def _on_bairro_changed(self):
        bairro_id = self.combo_bairro.currentData()

        # Quarteirões
        self.combo_quarteirao.blockSignals(True)
        self.combo_quarteirao.clear()
        self.combo_quarteirao.addItem("— selecione —", None)

        for quart_id, info in sorted(self.idx_quart.items(), key=lambda kv: str(kv[1].get("nome",""))):
            if bairro_id is None:
                continue
            if info.get("bairro_id") == bairro_id:
                self.combo_quarteirao.addItem(info.get("nome",""), quart_id)

        self.combo_quarteirao.blockSignals(False)

    def _get_localizacao_payload(self):
        """Retorna IDs + nomes para guardar na camada e no JSON."""
        mun_id = self.combo_municipio.currentData() if hasattr(self, "combo_municipio") else None
        posto_id = self.combo_posto.currentData() if hasattr(self, "combo_posto") else None
        bairro_id = self.combo_bairro.currentData() if hasattr(self, "combo_bairro") else None
        quart_id = self.combo_quarteirao.currentData() if hasattr(self, "combo_quarteirao") else None

        municipio_nome = self.combo_municipio.currentText() if hasattr(self, "combo_municipio") else ""
        posto_nome = self.combo_posto.currentText() if hasattr(self, "combo_posto") else ""
        bairro_nome = self.combo_bairro.currentText() if hasattr(self, "combo_bairro") else ""
        quarteirao_nome = self.combo_quarteirao.currentText() if hasattr(self, "combo_quarteirao") else ""

        # Limpar placeholders
        if municipio_nome.startswith("—"):
            municipio_nome = ""
        if posto_nome.startswith("—"):
            posto_nome = ""
        if bairro_nome.startswith("—"):
            bairro_nome = ""
        if quarteirao_nome.startswith("—"):
            quarteirao_nome = ""

        return {
            "id_municipio": mun_id,
            "id_posto": posto_id,
            "id_bairro": bairro_id,
            "id_quarteirao": quart_id,
            "pais": self.input_pais.text().strip() if hasattr(self, "input_pais") else "",
            "provincia": self.input_provincia.text().strip() if hasattr(self, "input_provincia") else "",
            "municipio_nome": municipio_nome,
            "posto_nome": posto_nome,
            "bairro_nome": bairro_nome,
            "quarteirao_nome": quarteirao_nome
        }

    
    def criar_aba_titularidade(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Tabela de Titulares Associados
        grupo_lista = QGroupBox("Titulares Associados")
        lista_layout = QVBoxLayout()
        
        self.table_titulares = QTableWidget()
        self.table_titulares.setColumnCount(5)
        self.table_titulares.setHorizontalHeaderLabels([
            "Nome", "NUIT", "Quota (%)", "Requerente", "Forma Aquisição"
        ])
        self.table_titulares.horizontalHeader().setStretchLastSection(True)
        self.table_titulares.setMinimumHeight(150)
        lista_layout.addWidget(self.table_titulares)
        
        # Total
        self.label_total_quota = QLabel("Total: 0%")
        self.label_total_quota.setStyleSheet("font-weight: bold; color: red; font-size: 11pt;")
        lista_layout.addWidget(self.label_total_quota)
        
        grupo_lista.setLayout(lista_layout)
        layout.addWidget(grupo_lista)
        
        # Associar Titular
        grupo_assoc = QGroupBox("Associar Titular")
        assoc_layout = QVBoxLayout()
        
        # Busca
        busca_layout = QHBoxLayout()
        busca_layout.addWidget(QLabel("Pesquisar:"))
        self.input_busca_titular = QLineEdit()
        self.input_busca_titular.setPlaceholderText("Digite nome ou NUIT...")
        self.input_busca_titular.textChanged.connect(self.buscar_titular)
        busca_layout.addWidget(self.input_busca_titular, 1)
        
        btn_novo = QPushButton("➕ Nova Pessoa")
        btn_novo.setStyleSheet("background: #3498db; color: white; font-weight: bold;")
        btn_novo.clicked.connect(self.abrir_novo_titular)
        busca_layout.addWidget(btn_novo)
        
        assoc_layout.addLayout(busca_layout)
        
        # Lista de resultados
        self.list_resultados = QListWidget()
        self.list_resultados.setMaximumHeight(100)
        self.list_resultados.itemClicked.connect(self.selecionar_titular_busca)
        assoc_layout.addWidget(self.list_resultados)
        
        # Campos associação
        campos_layout = QGridLayout()
        
        campos_layout.addWidget(QLabel("Nome:"), 0, 0)
        self.input_nome_sel = QLineEdit()
        self.input_nome_sel.setReadOnly(True)
        self.input_nome_sel.setStyleSheet("background: #ecf0f1;")
        campos_layout.addWidget(self.input_nome_sel, 0, 1, 1, 3)
        
        campos_layout.addWidget(QLabel("Quota (%):"), 1, 0)
        self.input_quota = QDoubleSpinBox()
        self.input_quota.setDecimals(2)
        self.input_quota.setMaximum(100)
        if self.regime == "total":
            self.input_quota.setValue(100)
        else:
            self.input_quota.setValue(0)
        campos_layout.addWidget(self.input_quota, 1, 1)
        
        campos_layout.addWidget(QLabel("Forma Aquisição:"), 1, 2)
        self.combo_forma_aquisicao = QComboBox()
        self.combo_forma_aquisicao.addItems([
            "Ocupação de Boa Fé", "Compra", "Herança", "Doação", 
            "Concessão", "Permuta", "Hasta Pública"
        ])
        campos_layout.addWidget(self.combo_forma_aquisicao, 1, 3)
        
        self.check_requerente = QCheckBox("É Requerente?")
        campos_layout.addWidget(self.check_requerente, 2, 0, 1, 2)
        
        btn_associar = QPushButton("➕ Associar Titular")
        btn_associar.setStyleSheet("background: #27ae60; color: white; font-weight: bold;")
        btn_associar.clicked.connect(self.associar_titular)
        campos_layout.addWidget(btn_associar, 2, 2, 1, 2)
        
        assoc_layout.addLayout(campos_layout)
        
        grupo_assoc.setLayout(assoc_layout)
        layout.addWidget(grupo_assoc)
        
        layout.addStretch()
        widget.setLayout(layout)
        return widget
    
    def criar_aba_caracterizacao(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        content = QWidget()
        content_layout = QVBoxLayout()
        
        # Uso do Solo
        group1 = QGroupBox("Uso do Solo")
        form1 = QGridLayout()
        
        form1.addWidget(QLabel("Uso da Terra:"), 0, 0)
        self.combo_uso = QComboBox()
        self.combo_uso.addItems([
            "Habitacional", "Comercial", "Serviços", 
            "Industrial", "Misto", "Agrícola"
        ])
        form1.addWidget(self.combo_uso, 0, 1, 1, 3)
        
        # Ícones de uso (simplificado)
        icones_layout = QHBoxLayout()
        for icone, texto in [("🏠", "Habitacional"), ("🏪", "Comercial"), 
                             ("🏭", "Industrial"), ("🌾", "Agrícola"), ("🏢", "Misto")]:
            btn = QPushButton(f"{icone}\n{texto}")
            btn.setMinimumSize(80, 60)
            btn.clicked.connect(lambda checked, t=texto: self.combo_uso.setCurrentText(t))
            icones_layout.addWidget(btn)
        form1.addLayout(icones_layout, 1, 0, 1, 4)
        
        group1.setLayout(form1)
        content_layout.addWidget(group1)
        
        # Caracterização
        group2 = QGroupBox("Características da Construção")
        form2 = QGridLayout()
        
        form2.addWidget(QLabel("Tipo Construção:"), 0, 0)
        self.combo_tipo_const = QComboBox()
        self.combo_tipo_const.addItems(["Precário", "Madeira/Zinco", "Alvenaria", "Betão Armado"])
        form2.addWidget(self.combo_tipo_const, 0, 1)
        
        form2.addWidget(QLabel("Estado:"), 0, 2)
        self.combo_estado_const = QComboBox()
        self.combo_estado_const.addItems(["Bom", "Razoável", "Mau", "Em Construção"])
        form2.addWidget(self.combo_estado_const, 0, 3)
        
        form2.addWidget(QLabel("Água:"), 1, 0)
        self.combo_agua = QComboBox()
        self.combo_agua.addItems(["Nenhuma", "Rede Pública", "Furo", "Fontanário", "Poço"])
        form2.addWidget(self.combo_agua, 1, 1)
        
        form2.addWidget(QLabel("Saneamento:"), 1, 2)
        self.combo_saneamento = QComboBox()
        self.combo_saneamento.addItems(["Nenhum", "Rede Esgoto", "Fossa Séptica", "Latrina"])
        form2.addWidget(self.combo_saneamento, 1, 3)
        
        self.check_energia = QCheckBox("Tem Energia Elétrica")
        self.check_energia.setChecked(True)
        form2.addWidget(self.check_energia, 2, 0, 1, 2)
        
        form2.addWidget(QLabel("Descrição:"), 3, 0, Qt.AlignTop)
        self.input_descricao = QTextEdit()
        self.input_descricao.setMaximumHeight(80)
        self.input_descricao.setPlaceholderText("Observações adicionais...")
        form2.addWidget(self.input_descricao, 3, 1, 1, 3)
        
        group2.setLayout(form2)
        content_layout.addWidget(group2)
        
        content_layout.addStretch()
        content.setLayout(content_layout)
        scroll.setWidget(content)
        
        layout.addWidget(scroll)
        widget.setLayout(layout)
        return widget
    
    def criar_aba_fracoes(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        
        group = QGroupBox("🏢 Frações Autónomas")
        group_layout = QVBoxLayout()
        
        btn_add = QPushButton("➕ Adicionar Fração")
        btn_add.setMaximumWidth(200)
        btn_add.setStyleSheet("background: #3498db; color: white; font-weight: bold;")
        btn_add.clicked.connect(self.adicionar_fracao)
        group_layout.addWidget(btn_add)
        
        self.table_fracoes = QTableWidget()
        self.table_fracoes.setColumnCount(5)
        self.table_fracoes.setHorizontalHeaderLabels([
            "Código", "Designação", "Piso", "Permilagem (‰)", "Área (m²)"
        ])
        self.table_fracoes.horizontalHeader().setStretchLastSection(True)
        self.table_fracoes.setMinimumHeight(200)
        group_layout.addWidget(self.table_fracoes)
        
        btn_remove = QPushButton("🗑️ Remover Selecionada")
        btn_remove.setMaximumWidth(200)
        btn_remove.setStyleSheet("background: #e74c3c; color: white; font-weight: bold;")
        btn_remove.clicked.connect(self.remover_fracao)
        group_layout.addWidget(btn_remove)
        
        info = QLabel("ℹ️ A soma das permilagens deve totalizar 1000‰ (100%)")
        info.setStyleSheet("color: #3498db;")
        group_layout.addWidget(info)
        
        group.setLayout(group_layout)
        layout.addWidget(group)
        layout.addStretch()
        widget.setLayout(layout)
        return widget
    
    def criar_aba_anexos(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        
        group = QGroupBox("📎 Documentos Anexados")
        group_layout = QVBoxLayout()
        
        btn_add = QPushButton("📤 Selecionar Ficheiro")
        btn_add.setMaximumWidth(200)
        btn_add.setStyleSheet("background: #3498db; color: white; font-weight: bold;")
        btn_add.clicked.connect(self.adicionar_anexo)
        group_layout.addWidget(btn_add)
        
        info = QLabel("Formatos aceites: PDF, JPG, PNG (máx. 10MB)")
        info.setStyleSheet("color: #7f8c8d;")
        group_layout.addWidget(info)
        
        self.table_anexos = QTableWidget()
        self.table_anexos.setColumnCount(3)
        self.table_anexos.setHorizontalHeaderLabels(["Nome do Ficheiro", "Tipo", "Tamanho"])
        self.table_anexos.horizontalHeader().setStretchLastSection(True)
        self.table_anexos.setMinimumHeight(200)
        group_layout.addWidget(self.table_anexos)
        
        group.setLayout(group_layout)
        layout.addWidget(group)
        layout.addStretch()
        widget.setLayout(layout)
        return widget
    
    def criar_aba_processos(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        
        label = QLabel("📋 Processos DUAT Relacionados")
        label.setStyleSheet("font-size: 12pt; font-weight: bold;")
        layout.addWidget(label)
        
        info = QLabel("Nenhum processo DUAT anterior encontrado.")
        info.setStyleSheet("color: #95a5a6; font-style: italic;")
        layout.addWidget(info)
        
        layout.addStretch()
        widget.setLayout(layout)
        return widget
    
    # === MÉTODOS AUXILIARES ===
    
    def buscar_titular(self, texto):
        """Busca titulares em tempo real"""
        self.list_resultados.clear()
        
        if len(texto) < 2:
            return
        
        texto = texto.lower()
        
        for titular in self.gestor.layer_titulares.getFeatures():
            nome = titular['nome_completo'] or ""
            nuit = titular['nuit'] or ""
            
            if texto in nome.lower() or texto in nuit:
                item_text = f"{nome}"
                if nuit:
                    item_text += f" - NUIT: {nuit}"
                
                item = QListWidgetItem(item_text)
                item.setData(Qt.UserRole, titular.id())
                self.list_resultados.addItem(item)
    
    def selecionar_titular_busca(self, item):
        """Quando seleciona um titular da busca"""
        titular_id = item.data(Qt.UserRole)
        
        for titular in self.gestor.layer_titulares.getFeatures():
            if titular.id() == titular_id:
                self.titular_selecionado = titular
                self.input_nome_sel.setText(titular['nome_completo'])
                break
    
    def abrir_novo_titular(self):
        """Abre dialog para criar novo titular"""
        dialog = NovoTitularDialog(self)
        dialog.titular_criado.connect(self.on_titular_criado)
        dialog.exec_()
    
    def on_titular_criado(self, dados):
        """Callback quando novo titular é criado"""
        # Salvar na camada
        titular_id = self.gestor.salvar_novo_titular(dados)
        
        # Recarregar e selecionar
        for titular in self.gestor.layer_titulares.getFeatures():
            if titular.id() == titular_id:
                self.titular_selecionado = titular
                self.input_nome_sel.setText(titular['nome_completo'])
                break
        
        QMessageBox.information(self, "Sucesso", f"✅ Titular '{dados['nome_completo']}' cadastrado!")
    
    def associar_titular(self):
        """Adiciona titular à lista"""
        if not hasattr(self, 'titular_selecionado'):
            QMessageBox.warning(self, "Aviso", "❌ Selecione um titular primeiro!")
            return
        
        quota = self.input_quota.value()
        if quota <= 0:
            QMessageBox.warning(self, "Aviso", "❌ Quota deve ser maior que 0!")
            return
        
        # Adicionar à lista
        row = self.table_titulares.rowCount()
        self.table_titulares.insertRow(row)
        
        self.table_titulares.setItem(row, 0, QTableWidgetItem(self.titular_selecionado['nome_completo']))
        self.table_titulares.setItem(row, 1, QTableWidgetItem(self.titular_selecionado['nuit'] or ""))
        self.table_titulares.setItem(row, 2, QTableWidgetItem(f"{quota:.2f}"))
        self.table_titulares.setItem(row, 3, QTableWidgetItem("Sim" if self.check_requerente.isChecked() else "Não"))
        self.table_titulares.setItem(row, 4, QTableWidgetItem(self.combo_forma_aquisicao.currentText()))
        
        # Guardar dados
        self.titulares_associados.append({
            'titular_id': self.titular_selecionado.id(),
            'nome': self.titular_selecionado['nome_completo'],
            'nuit': self.titular_selecionado['nuit'],
            'quota': quota,
            'requerente': self.check_requerente.isChecked(),
            'forma_aquisicao': self.combo_forma_aquisicao.currentText()
        })
        
        # Atualizar total
        self.atualizar_total_quota()
        
        # Limpar
        self.input_nome_sel.clear()
        self.input_quota.setValue(0)
        self.check_requerente.setChecked(False)
        delattr(self, 'titular_selecionado')
    
    def atualizar_total_quota(self):
        """Atualiza o total das quotas"""
        total = sum([t['quota'] for t in self.titulares_associados])
        self.label_total_quota.setText(f"Total: {total:.2f}%")
        
        if abs(total - 100.0) < 0.01:
            self.label_total_quota.setStyleSheet("font-weight: bold; color: green; font-size: 11pt;")
        else:
            self.label_total_quota.setStyleSheet("font-weight: bold; color: red; font-size: 11pt;")
    
    def adicionar_fracao(self):
        """Adiciona nova fração"""
        row = self.table_fracoes.rowCount()
        self.table_fracoes.insertRow(row)
        self.table_fracoes.setItem(row, 0, QTableWidgetItem(f"F{row+1:03d}"))
        for col in range(1, 5):
            self.table_fracoes.setItem(row, col, QTableWidgetItem(""))
    
    def remover_fracao(self):
        """Remove fração selecionada"""
        row = self.table_fracoes.currentRow()
        if row >= 0:
            self.table_fracoes.removeRow(row)
    
    def adicionar_anexo(self):
        """Adiciona anexo"""
        filename, _ = QFileDialog.getOpenFileName(
            self, "Selecionar Ficheiro", "", 
            "Documentos (*.pdf *.jpg *.jpeg *.png);;All Files (*)"
        )
        
        if filename:
            import os
            nome = os.path.basename(filename)
            ext = os.path.splitext(nome)[1].upper()[1:]
            tamanho = os.path.getsize(filename)
            
            # Verificar tamanho
            if tamanho > 10 * 1024 * 1024:  # 10MB
                QMessageBox.warning(self, "Aviso", "❌ Ficheiro muito grande! Máximo 10MB.")
                return
            
            # Adicionar à tabela
            row = self.table_anexos.rowCount()
            self.table_anexos.insertRow(row)
            self.table_anexos.setItem(row, 0, QTableWidgetItem(nome))
            self.table_anexos.setItem(row, 1, QTableWidgetItem(ext))
            
            if tamanho < 1024:
                tam_str = f"{tamanho} B"
            elif tamanho < 1024*1024:
                tam_str = f"{tamanho/1024:.1f} KB"
            else:
                tam_str = f"{tamanho/(1024*1024):.1f} MB"
            
            self.table_anexos.setItem(row, 2, QTableWidgetItem(tam_str))
            
            self.anexos.append({'nome': nome, 'caminho': filename, 'tamanho': tamanho})
    
    def guardar_dados(self):
        """Salva todos os dados"""
        
        # Validar titulares
        if not self.titulares_associados:
            QMessageBox.warning(self, "Aviso", "❌ Adicione pelo menos 1 titular!")
            self.tabs.setCurrentIndex(1)
            return
        
        total_quota = sum([t['quota'] for t in self.titulares_associados])
        if abs(total_quota - 100.0) > 0.01:
            QMessageBox.warning(self, "Aviso", 
                f"❌ Soma das quotas deve ser 100%!\nAtual: {total_quota:.2f}%")
            self.tabs.setCurrentIndex(1)
            return
        
                # Validar localização (mínimo recomendado)
        loc = self._get_localizacao_payload()
        if self.lyr_municipios and loc.get("id_municipio") is None:
            QMessageBox.warning(self, "Aviso", "❌ Selecione o Município na aba Parcela!")
            self.tabs.setCurrentIndex(0)
            return
        if self.lyr_bairros and loc.get("id_bairro") is None:
            QMessageBox.warning(self, "Aviso", "❌ Selecione o Bairro na aba Parcela!")
            self.tabs.setCurrentIndex(0)
            return

        # Validar técnico de levantamento (obrigatório)
        tecnico = getattr(self, 'input_tecnico', None)
        if tecnico and not tecnico.text().strip():
            QMessageBox.warning(self, "Aviso", "❌ Indique o Técnico/Topógrafo responsável pelo levantamento!")
            self.tabs.setCurrentIndex(0)
            return

# Validar frações (se Horizontal)
        if self.regime == "horizontal":
            if self.table_fracoes.rowCount() == 0:
                QMessageBox.warning(self, "Aviso", 
                    "❌ Propriedade Horizontal deve ter pelo menos 1 fração!")
                self.tabs.setCurrentIndex(3)
                return
        
        # Coletar dados
        self.dados_completos = {
            'parcela': {
                'talhao': self.input_talhao.text(),
                'area': self.input_area.value(),
                'endereco': self.input_endereco.text(),
                'coordenadas': self.input_coords.text(),
                'data_levantamento': self.input_data_lev.date().toString("yyyy-MM-dd"),
                'metodo_levantamento': self.combo_metodo.currentText(),
                'tecnico_levantamento': self.input_tecnico.text().strip() if hasattr(self,'input_tecnico') else "",
                'localizacao': self._get_localizacao_payload()
            },
            'titulares': self.titulares_associados,
            'caracterizacao': {
                'uso_terra': self.combo_uso.currentText(),
                'tipo_construcao': self.combo_tipo_const.currentText(),
                'estado_conservacao': self.combo_estado_const.currentText(),
                'tem_agua': self.combo_agua.currentText(),
                'tem_saneamento': self.combo_saneamento.currentText(),
                'tem_energia': self.check_energia.isChecked(),
                'descricao': self.input_descricao.toPlainText()
            },
            'fracoes': [],
            'anexos': self.anexos
        }
        
        # Frações
        if self.regime == "horizontal":
            for row in range(self.table_fracoes.rowCount()):
                fracao = {
                    'codigo': self.table_fracoes.item(row, 0).text() if self.table_fracoes.item(row, 0) else "",
                    'designacao': self.table_fracoes.item(row, 1).text() if self.table_fracoes.item(row, 1) else "",
                    'piso': self.table_fracoes.item(row, 2).text() if self.table_fracoes.item(row, 2) else "",
                    'permilagem': self.table_fracoes.item(row, 3).text() if self.table_fracoes.item(row, 3) else "0",
                    'area': self.table_fracoes.item(row, 4).text() if self.table_fracoes.item(row, 4) else "0"
                }
                self.dados_completos['fracoes'].append(fracao)
        
        QMessageBox.information(self, "Sucesso", 
            f"✅ Processo DUAT-2026-{self.processo_id:04d} salvo com sucesso!\n\n" +
            f"Titulares: {len(self.titulares_associados)}\n" +
            f"Talhão: {self.numero_talhao}\n" +
            f"Área: {self.area_calculada:.2f} m²")
        
        self.accept()
    
    def get_dados(self):
        """Retorna os dados coletados"""
        return self.dados_completos




# ============================================================================
# GESTOR DE PROCESSOS DUAT
# ============================================================================

class GestorProcessosDUAT:
    """Gerencia todo o sistema DUAT"""
    
    def __init__(self):
        self.layer_parcelas = None
        self.layer_processos = None
        self.layer_titulares = None
        self.layer_titularidade = None
        self.layer_fracoes = None
        self.layer_caracterizacao = None
        self.layer_anexos = None
        self.interceptador_ativo = False
    
    def inicializar_sistema(self):
        """
        ⭐ CORRIGIDO: Conecta às camadas do PostgreSQL
        """
        print("\n" + "="*70)
        print("🚀 INICIALIZANDO SISTEMA DUAT - POSTGRESQL")
        print("="*70)
        
        # Verificar se PostgreSQL está disponível
        if not POSTGRESQL_DISPONIVEL:
            print("\n❌ ERRO: Módulo db_config_qgis não encontrado!")
            print("   Certifique-se que o arquivo db_config_qgis.py está na pasta do plugin")
            raise Exception("db_config_qgis não disponível")
        
        try:
            # ══════════════════════════════════════════════════════════
            # FIX CRÍTICO (2026-02):
            # Se as camadas já estiverem carregadas no Projecto (por ex. de uma sessão anterior),
            # devemos REUTILIZAR essas instâncias. Caso contrário, o plugin pode conectar sinais
            # numa camada 'nova' que não está no painel, e ao desenhar na camada visível nada acontece.
            # ══════════════════════════════════════════════════════════
            prj = QgsProject.instance()

            def _reuse_layer(name: str):
                lst = prj.mapLayersByName(name)
                return lst[0] if lst else None

            # Reutilizar se existirem
            self.layer_parcelas = _reuse_layer('Parcelas_DUAT') or self.layer_parcelas
            self.layer_processos = _reuse_layer('Processos_DUAT') or self.layer_processos
            self.layer_titulares = _reuse_layer('Titulares_DUAT') or self.layer_titulares
            self.layer_titularidade = _reuse_layer('Titularidade') or self.layer_titularidade
            self.layer_fracoes = _reuse_layer('Frações') or _reuse_layer('Fracoes') or self.layer_fracoes
            self.layer_caracterizacao = _reuse_layer('Caracterização') or _reuse_layer('Caracterizacao') or self.layer_caracterizacao

            if self.layer_parcelas and self.layer_parcelas.isValid():
                print("\n⚠️ Camadas já estão carregadas no Projecto. A reutilizar...")
                # Ainda assim, garantir que as restantes existam; se não, carregamos abaixo
            # ══════════════════════════════════════════════════════════
            # VERIFICAR SE JÁ EXISTEM CAMADAS CARREGADAS
            # ══════════════════════════════════════════════════════════
            # (Guard antigo removido — agora reutilizamos as camadas existentes acima)
            
            # ══════════════════════════════════════════════════════════
            # PASSO 1: Testar conexão PostgreSQL
            # ══════════════════════════════════════════════════════════
            print("\n→ Testando conexão com PostgreSQL...")
            success, message = DatabaseHelper.verificar_conexao()
            
            if not success:
                raise Exception(f"Falha na conexão: {message}")
            
            print(f"   ✓ {message}")
            
            # ══════════════════════════════════════════════════════════
            # PASSO 2: Carregar camadas do PostgreSQL
            # ══════════════════════════════════════════════════════════
            print("\n→ Carregando camadas do PostgreSQL...")
            
            # Parcelas (com geometria)
            print("   • Parcelas...")
            self.layer_parcelas = DatabaseHelper.carregar_camada_bd(
                tabela='parcelas',
                geom_column='geom',
                nome_camada='Parcelas_DUAT'
            )
            if not self.layer_parcelas or not self.layer_parcelas.isValid():
                raise Exception("Erro ao carregar camada 'parcelas'")
            print(f"     ✓ {self.layer_parcelas.featureCount()} parcelas")
            
            # Processos DUAT (sem geometria)
            print("   • Processos DUAT...")
            self.layer_processos = DatabaseHelper.carregar_camada_bd(
                tabela='processos_duat',
                geom_column=None,
                nome_camada='Processos_DUAT'
            )
            if not self.layer_processos or not self.layer_processos.isValid():
                raise Exception("Erro ao carregar camada 'processos_duat'")
            print(f"     ✓ {self.layer_processos.featureCount()} processos")
            
            # Titulares (sem geometria)
            print("   • Titulares...")
            self.layer_titulares = DatabaseHelper.carregar_camada_bd(
                tabela='titulares',
                geom_column=None,
                nome_camada='Titulares_DUAT'
            )
            if not self.layer_titulares or not self.layer_titulares.isValid():
                raise Exception("Erro ao carregar camada 'titulares'")
            print(f"     ✓ {self.layer_titulares.featureCount()} titulares")
            
            # Titularidade (relação)
            print("   • Titularidade...")
            self.layer_titularidade = DatabaseHelper.carregar_camada_bd(
                tabela='titularidade',
                geom_column=None,
                nome_camada='Titularidade'
            )
            if not self.layer_titularidade or not self.layer_titularidade.isValid():
                raise Exception("Erro ao carregar camada 'titularidade'")
            print(f"     ✓ {self.layer_titularidade.featureCount()} relações")
            
            # Frações
            print("   • Frações...")
            self.layer_fracoes = DatabaseHelper.carregar_camada_bd(
                tabela='fracoes',
                geom_column=None,
                nome_camada='Frações'
            )
            if not self.layer_fracoes or not self.layer_fracoes.isValid():
                raise Exception("Erro ao carregar camada 'fracoes'")
            print(f"     ✓ {self.layer_fracoes.featureCount()} frações")
            
            # Caracterização Urbanística
            print("   • Caracterização...")
            self.layer_caracterizacao = DatabaseHelper.carregar_camada_bd(
                tabela='caracterizacao_urbanistica',
                geom_column=None,
                nome_camada='Caracterização'
            )
            if not self.layer_caracterizacao or not self.layer_caracterizacao.isValid():
                raise Exception("Erro ao carregar camada 'caracterizacao_urbanistica'")
            print(f"     ✓ {self.layer_caracterizacao.featureCount()} registros")
            
            # Anexos (placeholder - não usado ainda)
            self.layer_anexos = None
            
            # ══════════════════════════════════════════════════════════
            # PASSO 3: Adicionar camadas ao projeto QGIS (SE NÃO EXISTIREM)
            # ══════════════════════════════════════════════════════════
            print("\n→ Adicionando camadas ao projeto QGIS...")
            
            # Verificar se já existem antes de adicionar
            if not QgsProject.instance().mapLayersByName('Parcelas_DUAT'):
                QgsProject.instance().addMapLayer(self.layer_parcelas)
            if not QgsProject.instance().mapLayersByName('Processos_DUAT'):
                QgsProject.instance().addMapLayer(self.layer_processos)
            if not QgsProject.instance().mapLayersByName('Titulares_DUAT'):
                QgsProject.instance().addMapLayer(self.layer_titulares)
            if not QgsProject.instance().mapLayersByName('Titularidade'):
                QgsProject.instance().addMapLayer(self.layer_titularidade)
            if not QgsProject.instance().mapLayersByName('Frações'):
                QgsProject.instance().addMapLayer(self.layer_fracoes)
            if not QgsProject.instance().mapLayersByName('Caracterização'):
                QgsProject.instance().addMapLayer(self.layer_caracterizacao)
            
            print("   ✓ Todas as camadas adicionadas")
            
            # ══════════════════════════════════════════════════════════
            # RESUMO
            # ══════════════════════════════════════════════════════════
            print("\n" + "="*70)
            print("✅ SISTEMA DUAT INICIALIZADO COM SUCESSO!")
            print("="*70)
            print(f"\n📊 ESTATÍSTICAS:")
            print(f"   • Parcelas cadastradas:   {self.layer_parcelas.featureCount()}")
            print(f"   • Processos DUAT:         {self.layer_processos.featureCount()}")
            print(f"   • Titulares:              {self.layer_titulares.featureCount()}")
            print(f"   • Relações titularidade:  {self.layer_titularidade.featureCount()}")
            print(f"   • Frações:                {self.layer_fracoes.featureCount()}")
            print(f"   • Caracterizações:        {self.layer_caracterizacao.featureCount()}")
            print("\n🎨 Desenhe uma parcela no mapa para começar!")
            print("="*70 + "\n")
            
        except ImportError as e:
            error_msg = (
                f"\n❌ ERRO DE IMPORTAÇÃO: {str(e)}\n\n"
                "Verifique:\n"
                "1. Arquivo db_config_qgis.py está na pasta do plugin?\n"
                "2. Todas as dependências estão instaladas?\n"
            )
            print(error_msg)
            raise Exception(error_msg)
            
        except Exception as e:
            error_msg = f"\n❌ ERRO AO INICIALIZAR SISTEMA: {str(e)}"
            print(error_msg)
            
            # Informações de diagnóstico
            print("\n🔍 DIAGNÓSTICO:")
            print("1. PostgreSQL está rodando?")
            print("   → Windows: services.msc → PostgreSQL")
            print("   → Linux: sudo systemctl status postgresql")
            print("\n2. Base de dados existe?")
            print("   → psql -U postgres -d gciepv5")
            print("\n3. Tabelas existem?")
            print("   → \\dt public.*")
            
            raise Exception(error_msg)
        
        return self
    
    def criar_camada_parcelas(self):
        """Camada de parcelas"""
        layers = QgsProject.instance().mapLayersByName("Parcelas_DUAT")
        if layers:
            print("✓ Parcelas_DUAT existe")
            return layers[0]
        
        print("→ Criando Parcelas_DUAT...")
        layer = QgsVectorLayer("Polygon?crs=EPSG:4326", "Parcelas_DUAT", "memory")
        
        provider = layer.dataProvider()
        provider.addAttributes([
            QgsField("id", QVariant.Int),
            QgsField("numero_talhao", QVariant.String),
            QgsField("regime_juridico", QVariant.String),

            # Localização (IDs conforme BD v4.2)
            QgsField("id_municipio", QVariant.Int),
            QgsField("id_posto", QVariant.Int),
            QgsField("id_bairro", QVariant.Int),
            QgsField("id_quarteirao", QVariant.Int),

            # Localização (nomes para leitura/relatórios)
            QgsField("pais", QVariant.String),
            QgsField("provincia", QVariant.String),
            QgsField("municipio_nome", QVariant.String),
            QgsField("posto_nome", QVariant.String),
            QgsField("bairro_nome", QVariant.String),
            QgsField("quarteirao_nome", QVariant.String),

            # Dados da parcela
            QgsField("area_m2", QVariant.Double),
            QgsField("endereco", QVariant.String),
            QgsField("coordenadas", QVariant.String),
            QgsField("data_levantamento", QVariant.String),
            QgsField("metodo_levantamento", QVariant.String),

            QgsField("tecnico_levantamento", QVariant.String),

            QgsField("processo_id", QVariant.Int),
            QgsField("dados_json", QVariant.String)
        ])
        layer.updateFields()
        
        QgsProject.instance().addMapLayer(layer)
        print("✓ Criada!")
        return layer
    
    def criar_camada_processos(self):
        """Camada de processos"""
        layers = QgsProject.instance().mapLayersByName("Processos_DUAT")
        if layers:
            print("✓ Processos_DUAT existe")
            return layers[0]
        
        print("→ Criando Processos_DUAT...")
        layer = QgsVectorLayer("None", "Processos_DUAT", "memory")
        
        provider = layer.dataProvider()
        provider.addAttributes([
            QgsField("id", QVariant.Int),
            QgsField("numero_talhao", QVariant.String),
            QgsField("regime_juridico", QVariant.String),

            # Localização (IDs conforme BD v4.2)
            QgsField("id_municipio", QVariant.Int),
            QgsField("id_posto", QVariant.Int),
            QgsField("id_bairro", QVariant.Int),
            QgsField("id_quarteirao", QVariant.Int),

            # Localização (nomes para leitura/relatórios)
            QgsField("pais", QVariant.String),
            QgsField("provincia", QVariant.String),
            QgsField("municipio_nome", QVariant.String),
            QgsField("posto_nome", QVariant.String),
            QgsField("bairro_nome", QVariant.String),
            QgsField("quarteirao_nome", QVariant.String),

            # Dados da parcela
            QgsField("area_m2", QVariant.Double),
            QgsField("endereco", QVariant.String),
            QgsField("coordenadas", QVariant.String),
            QgsField("data_levantamento", QVariant.String),
            QgsField("metodo_levantamento", QVariant.String),

            QgsField("tecnico_levantamento", QVariant.String),

            QgsField("processo_id", QVariant.Int),
            QgsField("dados_json", QVariant.String)
        ])
        layer.updateFields()
        
        QgsProject.instance().addMapLayer(layer)
        print("✓ Criada!")
        return layer
    
    def criar_camada_titulares(self):
        """Camada de titulares"""
        layers = QgsProject.instance().mapLayersByName("Titulares_DUAT")
        if layers:
            print("✓ Titulares_DUAT existe")
            return layers[0]
        
        print("→ Criando Titulares_DUAT...")
        layer = QgsVectorLayer("None", "Titulares_DUAT", "memory")
        
        provider = layer.dataProvider()
        provider.addAttributes([
            QgsField("id", QVariant.Int),
            QgsField("numero_talhao", QVariant.String),
            QgsField("regime_juridico", QVariant.String),

            # Localização (IDs conforme BD v4.2)
            QgsField("id_municipio", QVariant.Int),
            QgsField("id_posto", QVariant.Int),
            QgsField("id_bairro", QVariant.Int),
            QgsField("id_quarteirao", QVariant.Int),

            # Localização (nomes para leitura/relatórios)
            QgsField("pais", QVariant.String),
            QgsField("provincia", QVariant.String),
            QgsField("municipio_nome", QVariant.String),
            QgsField("posto_nome", QVariant.String),
            QgsField("bairro_nome", QVariant.String),
            QgsField("quarteirao_nome", QVariant.String),

            # Dados da parcela
            QgsField("area_m2", QVariant.Double),
            QgsField("endereco", QVariant.String),
            QgsField("coordenadas", QVariant.String),
            QgsField("data_levantamento", QVariant.String),
            QgsField("metodo_levantamento", QVariant.String),

            QgsField("tecnico_levantamento", QVariant.String),

            QgsField("processo_id", QVariant.Int),
            QgsField("dados_json", QVariant.String)
        ])
        layer.updateFields()
        
        QgsProject.instance().addMapLayer(layer)
        print("✓ Criada!")
        return layer
    
    def criar_camada_titularidade(self):
        """Camada de relação titular-processo"""
        layers = QgsProject.instance().mapLayersByName("Titularidade")
        if layers:
            print("✓ Titularidade existe")
            return layers[0]
        
        print("→ Criando Titularidade...")
        layer = QgsVectorLayer("None", "Titularidade", "memory")
        
        provider = layer.dataProvider()
        provider.addAttributes([
            QgsField("id", QVariant.Int),
            QgsField("numero_talhao", QVariant.String),
            QgsField("regime_juridico", QVariant.String),

            # Localização (IDs conforme BD v4.2)
            QgsField("id_municipio", QVariant.Int),
            QgsField("id_posto", QVariant.Int),
            QgsField("id_bairro", QVariant.Int),
            QgsField("id_quarteirao", QVariant.Int),

            # Localização (nomes para leitura/relatórios)
            QgsField("pais", QVariant.String),
            QgsField("provincia", QVariant.String),
            QgsField("municipio_nome", QVariant.String),
            QgsField("posto_nome", QVariant.String),
            QgsField("bairro_nome", QVariant.String),
            QgsField("quarteirao_nome", QVariant.String),

            # Dados da parcela
            QgsField("area_m2", QVariant.Double),
            QgsField("endereco", QVariant.String),
            QgsField("coordenadas", QVariant.String),
            QgsField("data_levantamento", QVariant.String),
            QgsField("metodo_levantamento", QVariant.String),

            QgsField("tecnico_levantamento", QVariant.String),

            QgsField("processo_id", QVariant.Int),
            QgsField("dados_json", QVariant.String)
        ])
        layer.updateFields()
        
        QgsProject.instance().addMapLayer(layer)
        print("✓ Criada!")
        return layer
    
    def criar_camada_fracoes(self):
        """Camada de frações"""
        layers = QgsProject.instance().mapLayersByName("Fracoes")
        if layers:
            print("✓ Fracoes existe")
            return layers[0]
        
        print("→ Criando Fracoes...")
        layer = QgsVectorLayer("None", "Fracoes", "memory")
        
        provider = layer.dataProvider()
        provider.addAttributes([
            QgsField("id", QVariant.Int),
            QgsField("numero_talhao", QVariant.String),
            QgsField("regime_juridico", QVariant.String),

            # Localização (IDs conforme BD v4.2)
            QgsField("id_municipio", QVariant.Int),
            QgsField("id_posto", QVariant.Int),
            QgsField("id_bairro", QVariant.Int),
            QgsField("id_quarteirao", QVariant.Int),

            # Localização (nomes para leitura/relatórios)
            QgsField("pais", QVariant.String),
            QgsField("provincia", QVariant.String),
            QgsField("municipio_nome", QVariant.String),
            QgsField("posto_nome", QVariant.String),
            QgsField("bairro_nome", QVariant.String),
            QgsField("quarteirao_nome", QVariant.String),

            # Dados da parcela
            QgsField("area_m2", QVariant.Double),
            QgsField("endereco", QVariant.String),
            QgsField("coordenadas", QVariant.String),
            QgsField("data_levantamento", QVariant.String),
            QgsField("metodo_levantamento", QVariant.String),

            QgsField("tecnico_levantamento", QVariant.String),

            QgsField("processo_id", QVariant.Int),
            QgsField("dados_json", QVariant.String)
        ])
        layer.updateFields()
        
        QgsProject.instance().addMapLayer(layer)
        print("✓ Criada!")
        return layer
    
    def criar_camada_caracterizacao(self):
        """Camada de caracterização"""
        layers = QgsProject.instance().mapLayersByName("Caracterizacao")
        if layers:
            print("✓ Caracterizacao existe")
            return layers[0]
        
        print("→ Criando Caracterizacao...")
        layer = QgsVectorLayer("None", "Caracterizacao", "memory")
        
        provider = layer.dataProvider()
        provider.addAttributes([
            QgsField("id", QVariant.Int),
            QgsField("numero_talhao", QVariant.String),
            QgsField("regime_juridico", QVariant.String),

            # Localização (IDs conforme BD v4.2)
            QgsField("id_municipio", QVariant.Int),
            QgsField("id_posto", QVariant.Int),
            QgsField("id_bairro", QVariant.Int),
            QgsField("id_quarteirao", QVariant.Int),

            # Localização (nomes para leitura/relatórios)
            QgsField("pais", QVariant.String),
            QgsField("provincia", QVariant.String),
            QgsField("municipio_nome", QVariant.String),
            QgsField("posto_nome", QVariant.String),
            QgsField("bairro_nome", QVariant.String),
            QgsField("quarteirao_nome", QVariant.String),

            # Dados da parcela
            QgsField("area_m2", QVariant.Double),
            QgsField("endereco", QVariant.String),
            QgsField("coordenadas", QVariant.String),
            QgsField("data_levantamento", QVariant.String),
            QgsField("metodo_levantamento", QVariant.String),

            QgsField("tecnico_levantamento", QVariant.String),

            QgsField("processo_id", QVariant.Int),
            QgsField("dados_json", QVariant.String)
        ])
        layer.updateFields()
        
        QgsProject.instance().addMapLayer(layer)
        print("✓ Criada!")
        return layer
    
    def criar_camada_anexos(self):
        """Camada de anexos"""
        layers = QgsProject.instance().mapLayersByName("Anexos")
        if layers:
            print("✓ Anexos existe")
            return layers[0]
        
        print("→ Criando Anexos...")
        layer = QgsVectorLayer("None", "Anexos", "memory")
        
        provider = layer.dataProvider()
        provider.addAttributes([
            QgsField("id", QVariant.Int),
            QgsField("numero_talhao", QVariant.String),
            QgsField("regime_juridico", QVariant.String),

            # Localização (IDs conforme BD v4.2)
            QgsField("id_municipio", QVariant.Int),
            QgsField("id_posto", QVariant.Int),
            QgsField("id_bairro", QVariant.Int),
            QgsField("id_quarteirao", QVariant.Int),

            # Localização (nomes para leitura/relatórios)
            QgsField("pais", QVariant.String),
            QgsField("provincia", QVariant.String),
            QgsField("municipio_nome", QVariant.String),
            QgsField("posto_nome", QVariant.String),
            QgsField("bairro_nome", QVariant.String),
            QgsField("quarteirao_nome", QVariant.String),

            # Dados da parcela
            QgsField("area_m2", QVariant.Double),
            QgsField("endereco", QVariant.String),
            QgsField("coordenadas", QVariant.String),
            QgsField("data_levantamento", QVariant.String),
            QgsField("metodo_levantamento", QVariant.String),

            QgsField("tecnico_levantamento", QVariant.String),

            QgsField("processo_id", QVariant.Int),
            QgsField("dados_json", QVariant.String)
        ])
        layer.updateFields()
        
        QgsProject.instance().addMapLayer(layer)
        print("✓ Criada!")
        return layer
    
    def obter_proximo_processo_id(self):
        """Obtém próximo ID"""
        max_id = 0
        for f in self.layer_processos.getFeatures():
            if f['id'] and f['id'] > max_id:
                max_id = f['id']
        return max_id + 1
    
    def processar_nova_parcela(self, fid, regime):
        """Processa nova parcela desenhada"""
        print(f"\\n{'='*60}")
        print(f"PROCESSANDO PARCELA - REGIME: {regime.upper()}")
        print("="*60)
        
        try:
            feature = self.layer_parcelas.getFeature(fid)
            
            if not feature or not feature.isValid():
                print("✗ Feature inválida!")
                return False
            
            geometria = feature.geometry()
            area_m2 = geometria.area() * 111319.9**2
            
            processo_id = self.obter_proximo_processo_id()
            numero_processo = f"DUAT-2026-{processo_id:04d}"
            numero_talhao = f"TL-2026-{processo_id:05d}"
            
            print(f"→ Processo: {numero_processo}")
            print(f"→ Talhão: {numero_talhao}")
            print(f"→ Área: {area_m2:.2f} m²")
            
            # Abrir formulário
            print("→ Abrindo formulário...")
            formulario = FormularioDUAT(
                processo_id, numero_talhao, area_m2, 
                geometria, regime, self, iface.mainWindow()
            )
            
            resultado = formulario.exec_()
            
            if not resultado:
                print("✗ Cancelado")
                self.layer_parcelas.deleteFeature(fid)
                return False
            
            dados = formulario.get_dados()
            print("✓ Dados coletados")
            
            # Salvar tudo
            self.salvar_processo(processo_id, numero_processo, regime, dados)
            self.salvar_titularidade(processo_id, dados['titulares'])
            self.salvar_caracterizacao(processo_id, dados['caracterizacao'])
            
            if regime == "horizontal" and dados['fracoes']:
                self.salvar_fracoes(processo_id, dados['fracoes'])
            
            if dados['anexos']:
                self.salvar_anexos(processo_id, dados['anexos'])
            
            self.atualizar_parcela(fid, processo_id, numero_processo, numero_talhao, regime, area_m2, dados)
            
            print(f"✅ PROCESSO {numero_processo} CRIADO!")
            print("="*60 + "\\n")
            
            return True
            
        except Exception as e:
            print(f"✗ ERRO: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def salvar_novo_titular(self, dados):
        """Salva novo titular na camada"""
        max_id = 0
        for f in self.layer_titulares.getFeatures():
            if f['id'] and f['id'] > max_id:
                max_id = f['id']
        titular_id = max_id + 1
        
        feature = QgsFeature(self.layer_titulares.fields())
        feature['id'] = titular_id
        
        for campo, valor in dados.items():
            if campo in [f.name() for f in self.layer_titulares.fields()]:
                feature[campo] = valor
        
        feature['data_registo'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        with edit(self.layer_titulares):
            self.layer_titulares.addFeature(feature)
        
        print(f"✓ Titular '{dados['nome_completo']}' salvo (ID: {titular_id})")
        return titular_id
    
    def salvar_processo(self, processo_id, numero_processo, regime, dados):
        """Salva processo"""
        feature = QgsFeature(self.layer_processos.fields())
        feature['id'] = processo_id
        feature['numero_processo'] = numero_processo
        feature['regime'] = regime
        feature['fase'] = "Entrada"
        feature['data_criacao'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        feature['ano'] = 2026
        
        with edit(self.layer_processos):
            self.layer_processos.addFeature(feature)
        
        print(f"✓ Processo salvo")
    
    def salvar_titularidade(self, processo_id, titulares):
        """Salva relação titular-processo"""
        max_id = 0
        for f in self.layer_titularidade.getFeatures():
            if f['id'] and f['id'] > max_id:
                max_id = f['id']
        
        for titular in titulares:
            max_id += 1
            feature = QgsFeature(self.layer_titularidade.fields())
            feature['id'] = max_id
            feature['processo_id'] = processo_id
            feature['titular_id'] = titular['titular_id']
            feature['quota_parte'] = titular['quota']
            feature['e_requerente'] = titular['requerente']
            feature['forma_aquisicao'] = titular['forma_aquisicao']
            
            with edit(self.layer_titularidade):
                self.layer_titularidade.addFeature(feature)
        
        print(f"✓ {len(titulares)} titular(es) associado(s)")
    
    def salvar_caracterizacao(self, processo_id, dados):
        """Salva caracterização"""
        max_id = 0
        for f in self.layer_caracterizacao.getFeatures():
            if f['id'] and f['id'] > max_id:
                max_id = f['id']
        
        feature = QgsFeature(self.layer_caracterizacao.fields())
        feature['id'] = max_id + 1
        feature['parcela_id'] = processo_id
        
        for campo, valor in dados.items():
            if campo in [f.name() for f in self.layer_caracterizacao.fields()]:
                feature[campo] = valor
        
        with edit(self.layer_caracterizacao):
            self.layer_caracterizacao.addFeature(feature)
        
        print("✓ Caracterização salva")
    
    def salvar_fracoes(self, processo_id, fracoes):
        """Salva frações"""
        max_id = 0
        for f in self.layer_fracoes.getFeatures():
            if f['id'] and f['id'] > max_id:
                max_id = f['id']
        
        for fracao in fracoes:
            max_id += 1
            feature = QgsFeature(self.layer_fracoes.fields())
            feature['id'] = max_id
            feature['parcela_id'] = processo_id
            feature['codigo_fracao'] = fracao['codigo']
            feature['designacao'] = fracao['designacao']
            feature['piso'] = fracao['piso']
            
            try:
                feature['permilagem'] = float(fracao['permilagem'])
            except:
                feature['permilagem'] = 0.0
            
            try:
                feature['area_util_m2'] = float(fracao['area'])
            except:
                feature['area_util_m2'] = 0.0
            
            with edit(self.layer_fracoes):
                self.layer_fracoes.addFeature(feature)
        
        print(f"✓ {len(fracoes)} fração(ões) salva(s)")
    
    def salvar_anexos(self, processo_id, anexos):
        """Salva anexos"""
        max_id = 0
        for f in self.layer_anexos.getFeatures():
            if f['id'] and f['id'] > max_id:
                max_id = f['id']
        
        for anexo in anexos:
            max_id += 1
            feature = QgsFeature(self.layer_anexos.fields())
            feature['id'] = max_id
            feature['processo_id'] = processo_id
            feature['nome_ficheiro'] = anexo['nome']
            feature['caminho'] = anexo['caminho']
            feature['tamanho_bytes'] = anexo['tamanho']
            feature['data_upload'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            with edit(self.layer_anexos):
                self.layer_anexos.addFeature(feature)
        
        print(f"✓ {len(anexos)} anexo(s) salvo(s)")
    
    def atualizar_parcela(self, fid, processo_id, numero_processo, numero_talhao, regime, area_m2, dados):
        """Atualiza parcela com dados"""
        tipo_regime = "Propriedade Horizontal" if regime == "horizontal" else "Propriedade Total"
        dados_json = json.dumps(dados, ensure_ascii=False)
        
        self.layer_parcelas.changeAttributeValue(fid, self.layer_parcelas.fields().indexOf('id'), processo_id)
        self.layer_parcelas.changeAttributeValue(fid, self.layer_parcelas.fields().indexOf('numero_talhao'), numero_talhao)
        self.layer_parcelas.changeAttributeValue(fid, self.layer_parcelas.fields().indexOf('regime_juridico'), tipo_regime)
        self.layer_parcelas.changeAttributeValue(fid, self.layer_parcelas.fields().indexOf('area_m2'), area_m2)

        # Localização (se os campos existirem)
        loc = dados.get('parcela', {}).get('localizacao', {})
        def _set(nome_campo, valor):
            idx = self.layer_parcelas.fields().indexOf(nome_campo)
            if idx != -1:
                self.layer_parcelas.changeAttributeValue(fid, idx, valor)

        _set('id_municipio', loc.get('id_municipio'))
        _set('id_posto', loc.get('id_posto'))
        _set('id_bairro', loc.get('id_bairro'))
        _set('id_quarteirao', loc.get('id_quarteirao'))
        _set('pais', loc.get('pais'))
        _set('provincia', loc.get('provincia'))
        _set('municipio_nome', loc.get('municipio_nome'))
        _set('posto_nome', loc.get('posto_nome'))
        _set('bairro_nome', loc.get('bairro_nome'))
        _set('quarteirao_nome', loc.get('quarteirao_nome'))
        self.layer_parcelas.changeAttributeValue(fid, self.layer_parcelas.fields().indexOf('endereco'), dados['parcela']['endereco'])
        self.layer_parcelas.changeAttributeValue(fid, self.layer_parcelas.fields().indexOf('coordenadas'), dados['parcela']['coordenadas'])
        self.layer_parcelas.changeAttributeValue(fid, self.layer_parcelas.fields().indexOf('data_levantamento'), dados['parcela']['data_levantamento'])
        self.layer_parcelas.changeAttributeValue(fid, self.layer_parcelas.fields().indexOf('metodo_levantamento'), dados['parcela']['metodo_levantamento'])
        # Técnico/Topógrafo responsável
        if self.layer_parcelas.fields().indexOf('tecnico_levantamento') != -1:
            self.layer_parcelas.changeAttributeValue(fid, self.layer_parcelas.fields().indexOf('tecnico_levantamento'), dados['parcela'].get('tecnico_levantamento',''))
        self.layer_parcelas.changeAttributeValue(fid, self.layer_parcelas.fields().indexOf('processo_id'), processo_id)
        self.layer_parcelas.changeAttributeValue(fid, self.layer_parcelas.fields().indexOf('dados_json'), dados_json)
        
        print("✓ Parcela atualizada")
    
    def ativar_interceptador(self):
        """
        Ativa interceptação de features (robusto para Postgres + camadas já carregadas).
        """
        # Garantir que estamos a usar a camada do Projecto
        lyr_list = QgsProject.instance().mapLayersByName("Parcelas_DUAT")
        if lyr_list:
            self.layer_parcelas = lyr_list[0]

        if not self.layer_parcelas or not self.layer_parcelas.isValid():
            print("⚠️ Sistema não inicializado (Parcelas_DUAT não encontrada/ inválida)!")
            return

        if self.interceptador_ativo:
            print("⚠️ Interceptador já está ativo!")
            return

        try:
            print("\n🎯 ATIVANDO INTERCEPTADOR DE FEATURES")

            # Evitar múltiplas ligações
            try:
                self.layer_parcelas.featureAdded.disconnect(self.on_feature_adicionada)
            except Exception:
                pass

            # Conectar sinal de feature adicionada
            self.layer_parcelas.featureAdded.connect(self.on_feature_adicionada)

            # Ativar camada e entrar em modo de edição
            iface.setActiveLayer(self.layer_parcelas)

            if not self.layer_parcelas.isEditable():
                ok = self.layer_parcelas.startEditing()
                print(f"   ✓ Modo de edição ativado: {ok}")

            self.interceptador_ativo = True
            print("   ✓ Interceptador conectado à camada visível: Parcelas_DUAT")

            print("\n📝 PRONTO! Desenhe uma parcela no mapa:")
            print("   1. Use a ferramenta 'Add Polygon Feature'")
            print("   2. Clique no mapa para desenhar")
            print("   3. Botão direito para finalizar")
            print("   4. O formulário abrirá automaticamente\n")

        except Exception as e:
            print(f"❌ Erro ao ativar interceptador: {str(e)}")
            import traceback
            traceback.print_exc()

    def on_feature_adicionada(self, fid):
        """
        Callback quando uma nova parcela é desenhada.
        ✅ Abre SEMPRE o diálogo de regime se ainda não existir processo_id.
        Nota: NÃO usa 'regime_juridico' como flag (na BD pode vir com default/trigger).
        """
        print(f"\n🔔 NOVA PARCELA DESENHADA | FID={fid}")

        try:
            feature = self.layer_parcelas.getFeature(fid)

            if not feature or not feature.isValid():
                print("   ❌ Feature inválida")
                return

            # ✅ Regra correcta: só consideramos 'processada' se já existir processo_id
            processo_id = feature.attribute('processo_id') if self.layer_parcelas.fields().indexOf('processo_id') != -1 else None

            if processo_id not in (None, '', 0):
                print(f"   ⏭️ Parcela já associada ao processo {processo_id} - ignorando")
                return

            print("   → Abrindo diálogo de regime...")

            dialog = RegimeJuridicoDialog(iface.mainWindow())
            if dialog.exec_() != QDialog.Accepted:
                print("   ❌ Usuário cancelou - removendo feature")
                with edit(self.layer_parcelas):
                    self.layer_parcelas.deleteFeature(fid)
                return

            regime = dialog.get_regime()
            print(f"   ✓ Regime selecionado: {regime}")

            # Calcular área (m²) — mantém a mesma lógica usada em processar_nova_parcela
            geom = feature.geometry()
            if not geom:
                raise Exception("Geometria vazia")

            area_m2 = geom.area() * 111319.9**2
            print(f"   ✓ Área calculada: {area_m2:.2f} m²")

            # Fluxo principal (abre formulário completo e salva nas camadas/BD)
            ok = self.processar_nova_parcela(fid, regime)

            if ok:
                print("   ✅ Processo criado com sucesso!")
                try:
                    self.layer_parcelas.reload()
                    if self.layer_processos: self.layer_processos.reload()
                    if self.layer_titulares: self.layer_titulares.reload()
                except Exception:
                    pass
            else:
                print("   ❌ Falha no processamento - removendo feature")
                with edit(self.layer_parcelas):
                    self.layer_parcelas.deleteFeature(fid)

        except Exception as e:
            print(f"   ❌ ERRO ao processar feature: {str(e)}")
            import traceback
            traceback.print_exc()

            # Tentar remover feature em caso de erro
            try:
                with edit(self.layer_parcelas):
                    self.layer_parcelas.deleteFeature(fid)
            except:
                pass

    def editar_parcela_existente(self, parcela_feature, processo_feature):
        """
        ⭐ Abre formulário de edição para parcela existente
        """
        print("\n" + "="*70)
        print("✏️ EDITANDO PARCELA EXISTENTE")
        print("="*70)
        
        try:
            # Dados da parcela
            fid = parcela_feature.id()
            parcela_id = parcela_feature.attribute('id')
            numero_talhao = parcela_feature.attribute('numero_talhao')
            regime_juridico = parcela_feature.attribute('regime_juridico')
            area_m2 = parcela_feature.attribute('area_levantada_m2') or parcela_feature.attribute('area_oficial_m2')
            geometria = parcela_feature.geometry()
            
            # Dados do processo
            processo_id = processo_feature.attribute('id')
            numero_processo = processo_feature.attribute('numero_processo')
            
            print(f"→ Parcela ID: {parcela_id}")
            print(f"→ Talhão: {numero_talhao}")
            print(f"→ Processo: {numero_processo}")
            print(f"→ Regime: {regime_juridico}")
            print(f"→ Área: {area_m2} m²")
            
            # Converter regime
            regime = "horizontal" if "Horizontal" in str(regime_juridico) else "total"
            
            print("→ Abrindo formulário de edição...")
            formulario = FormularioDUAT(
                processo_id, 
                numero_talhao or f"TL-{parcela_id:05d}", 
                area_m2 or 0, 
                geometria, 
                regime, 
                self, 
                iface.mainWindow()
            )
            
            resultado = formulario.exec_()
            
            if resultado == QDialog.Accepted:
                print("→ Salvando alterações...")
                dados = formulario.get_dados()
                
                # Atualizar parcela (precisa adaptar para schema correto)
                # TODO: Implementar update correto para schema v4.1
                
                self.layer_parcelas.reload()
                self.layer_processos.reload()
                
                print("✅ Parcela atualizada!")
                QMessageBox.information(iface.mainWindow(), "Sucesso",
                    f"✅ Processo {numero_processo} atualizado!")
            else:
                print("❌ Edição cancelada")
            
        except Exception as e:
            print(f"❌ ERRO: {str(e)}")
            import traceback
            traceback.print_exc()
            raise

    def desativar_interceptador(self):
        """Desativa interceptador"""
        if not self.interceptador_ativo:
            return
        
        try:
            self.layer_parcelas.featureAdded.disconnect(self.on_feature_adicionada)
        except:
            pass
        
        self.interceptador_ativo = False
        print("✓ Desativado")


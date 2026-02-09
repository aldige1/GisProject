# 🚀 CORREÇÃO RÁPIDA - 5 MINUTOS

## ❌ PROBLEMA
Plugin mostra "Nenhum titular cadastrado" porque usa camadas temporárias em vez do PostgreSQL.

## ✅ SOLUÇÃO

### PASSO 1: Abrir arquivo
```
C:\Users\[SEU_USUARIO]\AppData\Roaming\QGIS\QGIS3\profiles\default\python\plugins\sistema_duat_completo\duat_sistema.py
```

### PASSO 2: Adicionar 1 linha (linha ~15)

**ENCONTRE:**
```python
import os
```

**ADICIONE LOGO ABAIXO:**
```python
from .db_config_qgis import DatabaseHelper, DatabaseConfig, GeoDataCache
```

**RESULTADO:**
```python
import os
from .db_config_qgis import DatabaseHelper, DatabaseConfig, GeoDataCache
```

---

### PASSO 3: Substituir função (linha ~1320)

**ENCONTRE:**
```python
def inicializar_sistema(self):
    """Cria todas as 7 camadas"""
    print("\n" + "="*60)
    print("INICIALIZANDO SISTEMA DUAT COMPLETO")
```

**APAGUE TUDO** desde `def inicializar_sistema` até o próximo `def` (aproximadamente 200 linhas)

**COLE ISTO:**
```python
def inicializar_sistema(self):
    """Conecta às camadas do PostgreSQL"""
    print("\n" + "="*60)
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
        print("\n→ Carregando camadas do banco...")
        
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
        
        self.layer_anexos = None
        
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
        
        print(f"\n✅ SISTEMA CONECTADO AO POSTGRESQL!")
        print(f"   • Parcelas: {self.layer_parcelas.featureCount()}")
        print(f"   • Titulares: {self.layer_titulares.featureCount()}")
        print(f"   • Processos: {self.layer_processos.featureCount()}")
        print("="*60 + "\n")
        
    except Exception as e:
        raise Exception(f"Erro ao inicializar: {str(e)}")
    
    return self
```

---

### PASSO 4: Salvar e testar

1. **Salvar** arquivo (Ctrl+S)
2. **Fechar** QGIS completamente
3. **Abrir** QGIS novamente
4. **Clicar** em "🏠 Iniciar Sistema"

**Resultado esperado:**
```
============================================================
INICIALIZANDO SISTEMA DUAT - POSTGRESQL
============================================================
→ Testando conexão PostgreSQL...
✓ Conexão OK! 1 países encontrados

→ Carregando camadas do banco...

✅ SISTEMA CONECTADO AO POSTGRESQL!
   • Parcelas: 19
   • Titulares: 14  ← Aqui vêm os titulares!
   • Processos: 13
============================================================
```

5. **Clicar** em "👥 Listar Titulares"

**Resultado esperado:**
```
👥 TITULARES (14)

• Ali Mussa
• Zainabo Juma
• Paulo Nyusi
• Teresa Muianga
• Bento Ussene
• João Manuel da Silva
• Família Macuácua (Herança)
• Filho 1 Macuácua
• Filha 2 Macuácua
• John Doe (Investidor)
• Hotel Golfinho Azul Lda
• Nacala Logistics Lda
• Mesquita Central de Nacala
• Conselho Municipal de Nacala
```

---

## 🎉 PRONTO!

Plugin agora conectado ao PostgreSQL com 14 titulares e 19 parcelas!

---

## ❓ PROBLEMAS?

### Erro: "No module named 'db_config_qgis'"
**Solução:** Copie o arquivo `db_config_qgis.py` para a pasta do plugin

### Erro: "Erro de conexão"
**Solução:** Verifique se PostgreSQL está rodando:
```bash
# Windows
services.msc → PostgreSQL

# Linux  
sudo systemctl status postgresql
```

### Ainda mostra 0 titulares
**Solução:** Execute os dados dummy:
```bash
psql -U postgres -d gciepv5 -f 02_script_V4.1_DummyData_ALINHADO_CORRIGIDO.sql
```

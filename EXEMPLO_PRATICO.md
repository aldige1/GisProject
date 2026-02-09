# EXEMPLO PRÁTICO - USO DO SISTEMA DUAT COM POSTGRESQL
═══════════════════════════════════════════════════════════════════════

Este documento mostra um exemplo completo de como usar o Sistema DUAT
integrado com PostgreSQL, do início ao fim.

═══════════════════════════════════════════════════════════════════════

## 📝 CENÁRIO EXEMPLO

Vamos cadastrar um novo processo DUAT para:

**Titular:** João Manuel da Silva
**Localização:** Bairro da Polana, Maputo
**Tipo:** Propriedade Total
**Uso:** Habitacional

═══════════════════════════════════════════════════════════════════════

## 🚀 PASSO A PASSO

### 1. PREPARAR A BASE DE DADOS

Primeiro, vamos inserir alguns dados geográficos básicos:

```sql
-- Conectar ao PostgreSQL
psql -U postgres -d gciepv5

-- Inserir dados geográficos mínimos
INSERT INTO geo_paises (nome) VALUES ('Moçambique');

INSERT INTO geo_provincias (id_pais, nome) VALUES 
(1, 'Maputo');

INSERT INTO geo_municipios (id_provincia, nome) VALUES 
(1, 'Maputo');

INSERT INTO geo_postos_admin (id_municipio, nome) VALUES 
(1, 'Posto Central Maputo');

INSERT INTO geo_bairros (id_posto, nome) VALUES 
(1, 'Polana'),
(1, 'Sommerschield'),
(1, 'Malhangalene');

INSERT INTO geo_quarteiroes (id_bairro, numero_nome) VALUES 
(1, 'Q1'),
(1, 'Q2'),
(1, 'Q3');

-- Verificar
SELECT * FROM geo_bairros;
```

### 2. ABRIR QGIS E INICIAR PLUGIN

1. **Abrir QGIS**
2. **Verificar se plugin está ativo:**
   - Menu: Plugins → Manage and Install Plugins
   - Procurar: "Sistema DUAT Completo"
   - ☑ Deve estar marcado

3. **Clicar em 🏠 "Iniciar Sistema DUAT"**
   - Aguardar mensagem: "✅ Sistema DUAT ativado!"
   - Verificar no painel de camadas:
     * Parcelas_DUAT
     * Processos_DUAT
     * Titulares_DUAT
     * Titularidade
     * Frações
     * Caracterização

### 3. DESENHAR PARCELA NO MAPA

1. **Selecionar camada:** Parcelas_DUAT
2. **Entrar em modo de edição:** ✏️ (Toggle Editing)
3. **Selecionar ferramenta:** Add Polygon Feature
4. **Desenhar no mapa:**
   - Clicar nos vértices do polígono
   - Botão direito para finalizar
5. **Dialog aparece:** "Regime Jurídico da Propriedade"
   - Selecionar: 🏠 Propriedade Total
   - Clicar: "Iniciar Processo"

### 4. PREENCHER ABA: PARCELA

O formulário completo abre. Preencher primeira aba:

```
📍 Dados da Parcela:
- Nº Talhão: TL-2026-00001 (automático)
- Área: 450.50 m² (calculado)
- Endereço: Av. Julius Nyerere, Nº 450, Polana
- Coordenadas: 25.9692°S, 32.5732°E (automático)
- Data Levantamento: 29/01/2026
- Método: GPS RTK
- Técnico: António Macamo

🗺️ Localização:
- Província: Maputo (automático)
- Município: Maputo
- Posto Adm.: Posto Central Maputo
- Bairro: Polana
- Quarteirão: Q1
```

### 5. PREENCHER ABA: TITULARIDADE

Clicar na aba "👤 Titularidade"

#### Opção A: Buscar Titular Existente

```
🔍 Buscar Titular:
- Critério: Nome
- Valor: João Silva
- Clicar: 🔍 Buscar
```

Se não encontrar, criar novo:

#### Opção B: Criar Novo Titular

```
➕ Novo Titular:

Tipo de Pessoa: Singular

Dados Pessoais:
- Nome Completo: * João Manuel da Silva
- Gênero: Masculino
- Data Nascimento: 15/03/1980
- Estado Civil: Casado(a)
- Nacionalidade: Moçambique

Documentos:
- NUIT: 123456789
- BI/Passaporte: 080123456789A

Contatos:
- Telefone Principal: +258 84 123 4567
- Telefone Alternativo: +258 82 987 6543
- Email: joao.silva@email.com

Endereço:
- Av. Julius Nyerere, Nº 450
  Polana, Maputo

Clicar: ➕ Criar Titular
```

Após criar:

```
✓ Adicionar à Lista de Titulares:
- Clicar no titular criado
- Clicar: ➕ Adicionar (100%)
```

Lista de Titulares deve mostrar:
```
👤 João Manuel da Silva
   Quota: 100.00% | Forma: Ocupação de Boa Fé
   [✓ Requerente]
```

### 6. PREENCHER ABA: CARACTERIZAÇÃO

Clicar na aba "🏗️ Caracterização"

```
🏡 Uso da Terra:
- Uso Principal: 🏠 Habitacional

🏗️ Construção:
- Tipo: Betão Armado
- Estado: Bom
- Nº Pisos: 2
- Ano Construção: 2015

💧 Infraestrutura:
- Água: Rede Pública
- Saneamento: Rede Esgoto
- ☑ Tem Energia Elétrica

📝 Observações:
Casa térrea com quintal, bem conservada.
```

### 7. PULAR ABAS NÃO APLICÁVEIS

Como é Propriedade Total (não Horizontal):
- **Aba Frações:** Deixar vazia (só para condomínios)

### 8. ADICIONAR ANEXOS (OPCIONAL)

Clicar na aba "📎 Anexos"

```
Clicar: 📁 Adicionar Arquivo
Selecionar: requerimento_joao_silva.pdf
```

Lista mostrará:
```
📄 Anexos (1):
• requerimento_joao_silva.pdf [PDF, 2.3 MB]
```

### 9. REVISAR PROCESSOS

Clicar na aba "📋 Processos DUAT"

O sistema automaticamente criou:
```
📋 Histórico de Processos:
• DUAT-2026-0001 - Entrada (29/01/2026)
  Tipo: Regularização
  Finalidade: Habitacional
  Titular: João Manuel da Silva
```

### 10. GUARDAR DADOS

**Validações automáticas:**
- ✓ Nome titular preenchido
- ✓ Soma de quotas = 100%
- ✓ Pelo menos 1 titular
- ✓ Campos obrigatórios preenchidos

**Clicar:** 💾 Guardar

**Mensagem de sucesso:**
```
✅ Dados guardados com sucesso!

Processo: DUAT-2026-0001
Parcela: TL-2026-00001
Área: 450.50 m²
```

### 11. VERIFICAR NO POSTGRESQL

```sql
-- Verificar parcela criada
SELECT id, numero_talhao, area_oficial_m2, endereco_fisico
FROM parcelas
ORDER BY id DESC
LIMIT 1;

-- Resultado:
-- id | numero_talhao  | area_oficial_m2 | endereco_fisico
-- 1  | TL-2026-00001  | 450.50          | Av. Julius Nyerere, Nº 450, Polana

-- Verificar processo criado
SELECT id, numero_processo, fase_atual, finalidade_uso
FROM processos_duat
ORDER BY id DESC
LIMIT 1;

-- Resultado:
-- id | numero_processo | fase_atual | finalidade_uso
-- 1  | DUAT-2026-0001  | Entrada    | Habitacional

-- Verificar titular criado
SELECT id, nome_completo, nuit, telemovel_principal
FROM titulares
WHERE nome_completo LIKE '%João%Silva%';

-- Resultado:
-- id | nome_completo         | nuit      | telemovel_principal
-- 1  | João Manuel da Silva  | 123456789 | +258 84 123 4567

-- Verificar titularidade
SELECT t.id, t.id_processo, t.id_titular, t.quota_parte,
       p.numero_processo, tit.nome_completo
FROM titularidade t
JOIN processos_duat p ON t.id_processo = p.id
JOIN titulares tit ON t.id_titular = tit.id;

-- Resultado:
-- id | id_processo | id_titular | quota_parte | numero_processo | nome_completo
-- 1  | 1           | 1          | 100.00      | DUAT-2026-0001  | João Manuel da Silva

-- Verificar caracterização
SELECT id, id_parcela, tipo_construcao, tem_agua, tem_saneamento
FROM caracterizacao_urbanistica
WHERE id_parcela = 1;

-- Resultado:
-- id | id_parcela | tipo_construcao | tem_agua      | tem_saneamento
-- 1  | 1          | Betão Armado    | Rede Pública  | Rede Esgoto
```

═══════════════════════════════════════════════════════════════════════

## 🔄 EXEMPLO 2: PROPRIEDADE HORIZONTAL

Agora vamos criar um condomínio com 3 frações:

### 1. DESENHAR PARCELA

- Desenhar polígono maior (edifício)
- Dialog: Selecionar 🏢 **Propriedade Horizontal**

### 2. PREENCHER PARCELA

```
- Nº Talhão: TL-2026-00002
- Área: 1200.00 m²
- Endereço: Rua da Resistência, Nº 123, Sommerschield
```

### 3. PREENCHER TITULARIDADE

Adicionar 3 titulares (cada um com 1 fração):

```
1. Maria João Macuácua - Quota: 33.33%
2. Pedro António Cossa - Quota: 33.33%
3. Ana Paula Sitoe - Quota: 33.34%
                    Total: 100.00% ✓
```

### 4. PREENCHER CARACTERIZAÇÃO

```
Uso: 🏢 Misto (Habitacional + Comercial)
Tipo: Betão Armado
Estado: Em Construção
Nº Pisos: 4
```

### 5. PREENCHER FRAÇÕES

**Aba "🏢 Frações" agora está ativa!**

Clicar: ➕ Adicionar Fração

**Fração 1:**
```
- Código: F-001
- Designação: Apartamento T3 - Piso 1
- Piso: 1
- Uso: 🏠 Habitacional
- Permilagem: 333 ‰
- Área Útil: 120.00 m²

Clicar: ✓ Adicionar
```

**Fração 2:**
```
- Código: F-002
- Designação: Apartamento T2 - Piso 2
- Piso: 2
- Uso: 🏠 Habitacional
- Permilagem: 334 ‰
- Área Útil: 85.00 m²

Clicar: ✓ Adicionar
```

**Fração 3:**
```
- Código: F-003
- Designação: Loja Comercial - R/C
- Piso: 0
- Uso: 🏢 Comercial
- Permilagem: 333 ‰
- Área Útil: 95.00 m²

Clicar: ✓ Adicionar
```

**Validação automática:**
- Total permilagens: 333 + 334 + 333 = 1000 ‰ ✓

Lista mostra:
```
🏢 Frações Cadastradas (3):
• F-001: Apartamento T3 - Piso 1 [120m², 333‰]
• F-002: Apartamento T2 - Piso 2 [85m², 334‰]
• F-003: Loja Comercial - R/C [95m², 333‰]
```

### 6. GUARDAR

Clicar: 💾 Guardar

### 7. VERIFICAR NO POSTGRESQL

```sql
-- Verificar frações criadas
SELECT id, id_parcela, codigo_fracao, designacao, permilagem, area_util_m2
FROM fracoes
WHERE id_parcela = 2;

-- Resultado:
-- id | id_parcela | codigo_fracao | designacao                  | permilagem | area_util_m2
-- 1  | 2          | F-001         | Apartamento T3 - Piso 1     | 333.00     | 120.00
-- 2  | 2          | F-002         | Apartamento T2 - Piso 2     | 334.00     | 85.00
-- 3  | 2          | F-003         | Loja Comercial - R/C        | 333.00     | 95.00
```

═══════════════════════════════════════════════════════════════════════

## 📊 CONSULTAS ÚTEIS

### Listar todos os processos ativos

```sql
SELECT 
    pd.numero_processo,
    pd.fase_atual,
    p.numero_talhao,
    p.area_oficial_m2,
    b.nome AS bairro,
    string_agg(t.nome_completo, ', ') AS titulares
FROM processos_duat pd
JOIN parcelas p ON pd.id_parcela = p.id
LEFT JOIN geo_bairros b ON p.id_bairro = b.id
LEFT JOIN titularidade tt ON pd.id = tt.id_processo
LEFT JOIN titulares t ON tt.id_titular = t.id
WHERE pd.status_ativo = TRUE
GROUP BY pd.id, p.id, b.id
ORDER BY pd.data_entrada DESC;
```

### Estatísticas por bairro

```sql
SELECT 
    b.nome AS bairro,
    COUNT(p.id) AS total_parcelas,
    SUM(p.area_oficial_m2) AS area_total_m2,
    COUNT(DISTINCT pd.id) AS total_processos
FROM geo_bairros b
LEFT JOIN parcelas p ON b.id = p.id_bairro
LEFT JOIN processos_duat pd ON p.id = pd.id_parcela
GROUP BY b.id, b.nome
ORDER BY total_parcelas DESC;
```

### Titulares com múltiplas propriedades

```sql
SELECT 
    t.nome_completo,
    COUNT(tt.id) AS num_propriedades,
    string_agg(pd.numero_processo, ', ') AS processos
FROM titulares t
JOIN titularidade tt ON t.id = tt.id_titular
JOIN processos_duat pd ON tt.id_processo = pd.id
GROUP BY t.id
HAVING COUNT(tt.id) > 1
ORDER BY num_propriedades DESC;
```

═══════════════════════════════════════════════════════════════════════

## 🎯 PRÓXIMOS PASSOS

Agora que você já conhece o fluxo básico:

1. **Experimente criar mais parcelas**
2. **Teste diferentes tipos de uso da terra**
3. **Cadastre mais titulares**
4. **Adicione anexos**
5. **Explore as consultas SQL**

═══════════════════════════════════════════════════════════════════════

## 💡 DICAS PRÁTICAS

### Atalhos de Teclado no QGIS:
- **Ctrl+Alt+P**: Python Console
- **Ctrl+E**: Toggle Editing
- **V**: Pan/Mover mapa
- **I**: Identify/Info

### Boas Práticas:
1. Sempre teste conexão antes de iniciar
2. Faça backup regular da BD
3. Valide dados antes de guardar
4. Use nomes descritivos para parcelas
5. Mantenha dados geográficos atualizados

### Performance:
- Cache é limpo ao reiniciar QGIS
- Para grandes volumes: use filtros nas camadas
- Indexe campos frequentemente consultados

═══════════════════════════════════════════════════════════════════════

🎉 **PARABÉNS!**

Você agora sabe como usar o Sistema DUAT integrado com PostgreSQL!

═══════════════════════════════════════════════════════════════════════

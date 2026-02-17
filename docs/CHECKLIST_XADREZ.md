# 🔍 CHECKLIST: Problemas com Detecção de Xadrez

## ✅ O que foi melhorado no código:

1. **Flags de detecção mais robustas:**
   - `CALIB_CB_ADAPTIVE_THRESH` - adapta ao brilho local
   - `CALIB_CB_NORMALIZE_IMAGE` - normaliza iluminação
   - `CALIB_CB_FAST_CHECK` - descarta rapidamente se não for xadrez

2. **Refinamento de cantos:**
   - Usa `cornerSubPix()` para precisão sub-pixel
   - Melhora a qualidade da calibração

3. **Mensagens de erro mais claras:**
   - Indica o que fazer se não detectar

---

## 🧪 Como Testar se o Padrão Está Correto:

### Opção 1: Rodar script de teste
```bash
cd /home/suple/Desktop/suple360v2
python3 test_chessboard_detection.py
```

**O que o script faz:**
- Abre câmera em tempo real
- Tenta detectar o padrão xadrez
- Mostra taxa de detecção (%)
- Dá feedback se está OK ou não

**Como interpretar:**
- **> 80%** = ✅ Padrão perfeito
- **50-80%** = ⚠️ Ajuste iluminação/posição
- **< 50%** = ❌ Problema no padrão impresso

---

### Opção 2: Verificar manualmente o padrão

#### 📏 Medidas do padrão correto:

**Padrão:** 9 colunas × 6 linhas de **CANTOS INTERNOS**

```
┌─┬─┬─┬─┬─┬─┬─┬─┬─┬─┐
├─┼─┼─┼─┼─┼─┼─┼─┼─┼─┤  ← 9 cantos horizontais
├─┼─┼─┼─┼─┼─┼─┼─┼─┼─┤
├─┼─┼─┼─┼─┼─┼─┼─┼─┼─┤  ← 6 cantos verticais
├─┼─┼─┼─┼─┼─┼─┼─┼─┼─┤
├─┼─┼─┼─┼─┼─┼─┼─┼─┼─┤
├─┼─┼─┼─┼─┼─┼─┼─┼─┼─┤
└─┴─┴─┴─┴─┴─┴─┴─┴─┴─┘
```

**Conte os CANTOS (pontos onde 4 quadrados se encontram):**
- Horizontal: 9 cantos
- Vertical: 6 cantos
- **Total: 54 cantos internos**

**Tamanho dos quadrados:**
- Cada quadrado: **25mm × 25mm**
- Use régua para medir
- Se estiver < 24mm ou > 26mm, reimprima

---

## 🐛 Problemas Comuns e Soluções:

### Problema 1: "Padrão xadrez não detectado"

**Causas possíveis:**

1. **Escala de impressão errada**
   - ❌ Imprimiu com "Ajustar à página"
   - ✅ Deve imprimir em "Tamanho real" ou "100%"
   - **Como verificar:** Meça com régua (deve ter 25mm)

2. **Padrão amassado/dobrado**
   - ❌ Papel dobrado não funciona
   - ✅ Cole em papelão grosso ou MDF

3. **Iluminação ruim**
   - ❌ Sombras fortes, reflexos, muito escuro
   - ✅ Luz uniforme, sem sombras

4. **Padrão cortado/incompleto**
   - ❌ PDF foi cortado na impressão
   - ✅ Todo o padrão deve estar visível

5. **Padrão muito longe ou muito perto**
   - ❌ Câmera não consegue ver todos os cantos
   - ✅ Distância ideal: 30-80cm

---

### Problema 2: "Taxa de detecção baixa (< 50%)"

**Soluções:**

1. **Melhore a iluminação:**
   ```bash
   - Use luz de teto + luz lateral
   - Evite luz direta que cria sombras fortes
   - Teste em diferentes horários do dia
   ```

2. **Cole o padrão em superfície rígida:**
   ```bash
   - Papelão grosso (recomendado)
   - Placa de isopor
   - MDF fino
   ```

3. **Segure o padrão corretamente:**
   ```bash
   - Todo o padrão visível na câmera
   - Padrão perpendicular à câmera
   - Sem tremidas
   ```

---

### Problema 3: ArUco funciona mas xadrez não

**Explicação:**

ArUco é **mais robusto** que xadrez porque:
- Tem códigos de erro embutidos
- Detecta mesmo com distorção
- Funciona em ângulos variados

Xadrez é **mais sensível** porque:
- Precisa ver TODOS os 54 cantos
- Iluminação deve ser uniforme
- Padrão deve estar plano

**Solução:**
- Para calibração: use ArUco (mais fácil) ✅
- Para teste: use xadrez (mais preciso)

---

## 🔧 Melhorias Aplicadas no Código:

```python
# ANTES (básico):
ret, corners = cv2.findChessboardCorners(gray, (9, 6), None)

# DEPOIS (robusto):
flags = cv2.CALIB_CB_ADAPTIVE_THRESH + \
        cv2.CALIB_CB_NORMALIZE_IMAGE + \
        cv2.CALIB_CB_FAST_CHECK
ret, corners = cv2.findChessboardCorners(gray, (9, 6), flags)

# + Refinamento de cantos
criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)
corners_refined = cv2.cornerSubPix(gray, corners, (11, 11), (-1, -1), criteria)
```

**O que mudou:**
- Adapta melhor a iluminação
- Normaliza a imagem antes de detectar
- Refina posição dos cantos para maior precisão

---

## 📝 Recomendação:

1. **Teste o padrão com o script:**
   ```bash
   python3 test_chessboard_detection.py
   ```

2. **Se taxa < 50%, verifique:**
   - [ ] Escala de impressão (meça com régua)
   - [ ] Padrão está plano (cole em papelão)
   - [ ] Iluminação uniforme
   - [ ] Todos os 54 cantos visíveis

3. **Se continuar com problema:**
   - Use **ArUco** para calibração (mais fácil)
   - Xadrez é opcional (só para comparação)

---

## 🎯 Próximos Passos:

1. **Rode o teste:** `python3 test_chessboard_detection.py`
2. **Veja a taxa de detecção**
3. **Ajuste conforme necessário**
4. **Se OK (> 80%), tente calibrar novamente**

**Observação:** O código foi melhorado, então se o padrão estiver correto, deve funcionar agora! ✅

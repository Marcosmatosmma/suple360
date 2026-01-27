#!/usr/bin/env python3
"""
Script de teste para detecção de padrão xadrez
Use este script para testar se o padrão impresso está sendo detectado
"""

import cv2
import sys

def test_camera_chessboard():
    """Testa detecção de xadrez com a câmera"""
    
    print("="*60)
    print("TESTE DE DETECÇÃO DE PADRÃO XADREZ")
    print("="*60)
    print("\nInstruções:")
    print("1. Segure o padrão xadrez impresso na frente da câmera")
    print("2. Mantenha o padrão plano e bem iluminado")
    print("3. O padrão deve estar completamente visível")
    print("4. Pressione 'q' para sair\n")
    
    # Importa Picamera2
    try:
        from picamera2 import Picamera2
    except ImportError:
        print("❌ Erro: Picamera2 não encontrado")
        print("   Execute: sudo apt install -y python3-picamera2")
        return
    
    # Inicializa câmera
    print("🎥 Inicializando câmera...")
    camera = Picamera2()
    config = camera.create_preview_configuration(main={"size": (1280, 720)})
    camera.configure(config)
    camera.start()
    
    print("✅ Câmera iniciada!\n")
    
    # Padrão xadrez: 9 cantos horizontais × 6 verticais
    pattern_size = (9, 6)
    
    # Flags para melhor detecção
    flags = cv2.CALIB_CB_ADAPTIVE_THRESH + cv2.CALIB_CB_NORMALIZE_IMAGE + cv2.CALIB_CB_FAST_CHECK
    
    # Critérios para refinamento de cantos
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)
    
    frame_count = 0
    detected_count = 0
    
    while True:
        # Captura frame
        frame = camera.capture_array()
        
        # Converte para RGB
        if frame.shape[2] == 4:
            frame = frame[:, :, :3]
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Converte para escala de cinza
        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
        
        # Tenta detectar xadrez
        ret, corners = cv2.findChessboardCorners(gray, pattern_size, flags)
        
        frame_count += 1
        
        if ret:
            detected_count += 1
            
            # Refina cantos
            corners_refined = cv2.cornerSubPix(gray, corners, (11, 11), (-1, -1), criteria)
            
            # Desenha cantos detectados
            cv2.drawChessboardCorners(frame, pattern_size, corners_refined, ret)
            
            # Calcula qualidade
            quality = int((len(corners_refined) / 54) * 100)
            
            # Texto de sucesso
            cv2.putText(frame, f"DETECTADO! Qualidade: {quality}%", 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 2)
            cv2.putText(frame, f"Cantos: {len(corners_refined)}/54", 
                       (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
            
            print(f"✅ Frame {frame_count}: DETECTADO ({quality}% qualidade)")
        else:
            # Texto de aguardando
            cv2.putText(frame, "Aguardando padrao xadrez 9x6...", 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 165, 255), 2)
            cv2.putText(frame, "Mantenha padrao plano e iluminado", 
                       (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        
        # Estatísticas
        if frame_count > 0:
            detection_rate = (detected_count / frame_count) * 100
            cv2.putText(frame, f"Taxa deteccao: {detection_rate:.1f}%", 
                       (10, frame.shape[0] - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        
        # Mostra frame (se possível)
        try:
            cv2.imshow('Teste Xadrez', frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        except:
            # Se não conseguir mostrar, só imprime
            if frame_count % 30 == 0:
                print(f"Frame {frame_count}: Taxa detecção = {detection_rate:.1f}%")
    
    camera.stop()
    cv2.destroyAllWindows()
    
    print("\n" + "="*60)
    print("RESULTADO DO TESTE")
    print("="*60)
    print(f"Total de frames: {frame_count}")
    print(f"Frames detectados: {detected_count}")
    print(f"Taxa de detecção: {detection_rate:.1f}%")
    
    if detection_rate > 80:
        print("\n✅ ÓTIMO! Padrão está sendo detectado corretamente")
    elif detection_rate > 50:
        print("\n⚠️  MÉDIO. Tente melhorar:")
        print("   - Iluminação mais uniforme")
        print("   - Padrão mais plano (cole em papelão)")
        print("   - Aproxime ou afaste o padrão")
    else:
        print("\n❌ PROBLEMA! Verifique:")
        print("   - Padrão impresso está correto? (9x6 cantos)")
        print("   - Escala de impressão é 100%?")
        print("   - Padrão está amassado ou com dobras?")
        print("   - Iluminação está adequada?")

if __name__ == "__main__":
    try:
        test_camera_chessboard()
    except KeyboardInterrupt:
        print("\n\n❌ Teste interrompido pelo usuário")
    except Exception as e:
        print(f"\n❌ Erro: {e}")
        import traceback
        traceback.print_exc()

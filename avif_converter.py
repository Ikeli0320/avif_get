#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AVIF 轉檔程式
支援將 JPG、PNG、HEIC 格式的圖片轉換為 AVIF 格式
"""

import os
import sys
from pathlib import Path
from PIL import Image

# 嘗試載入 HEIF 支援
try:
    from pillow_heif import register_heif_opener
    register_heif_opener()
    HEIF_SUPPORT = True
except ImportError:
    HEIF_SUPPORT = False

class AVIFConverter:
    def __init__(self, source_dir="source", target_dir="target"):
        """
        初始化轉檔器
        
        Args:
            source_dir (str): 來源圖片目錄
            target_dir (str): 目標輸出目錄
        """
        self.source_dir = Path(source_dir)
        self.target_dir = Path(target_dir)
        self.supported_formats = {'.jpg', '.jpeg', '.png', '.heic', '.heif'}
        
        # 確保目錄存在
        self.source_dir.mkdir(exist_ok=True)
        self.target_dir.mkdir(exist_ok=True)
    
    def get_image_files(self):
        """
        取得來源目錄中所有支援的圖片檔案
        
        Returns:
            list: 圖片檔案路徑列表
        """
        image_files = []
        for file_path in self.source_dir.iterdir():
            if file_path.is_file() and file_path.suffix.lower() in self.supported_formats:
                image_files.append(file_path)
        return image_files
    
    def convert_to_avif(self, source_path, quality=80, speed=6):
        """
        將單一圖片轉換為 AVIF 格式
        
        Args:
            source_path (Path): 來源圖片路徑
            quality (int): 壓縮品質 (0-100，預設80)
            speed (int): 編碼速度 (0-10，預設6，數值越小品質越好但速度越慢)
        
        Returns:
            bool: 轉換是否成功
        """
        try:
            # 檢查 AVIF 格式支援
            if 'AVIF' not in Image.registered_extensions().values():
                print(f"❌ 轉換失敗 {source_path.name}: 系統不支援 AVIF 格式")
                print("💡 請嘗試更新 Pillow 版本或安裝支援 AVIF 的版本")
                return False
            
            # 開啟圖片
            with Image.open(source_path) as img:
                # 如果是 RGBA 模式，轉換為 RGB
                if img.mode in ('RGBA', 'LA'):
                    # 建立白色背景
                    background = Image.new('RGB', img.size, (255, 255, 255))
                    if img.mode == 'RGBA':
                        background.paste(img, mask=img.split()[-1])  # 使用 alpha 通道作為遮罩
                    else:
                        background.paste(img)
                    img = background
                elif img.mode != 'RGB':
                    img = img.convert('RGB')
                
                # 生成輸出檔案名稱
                output_filename = source_path.stem + '.avif'
                output_path = self.target_dir / output_filename
                
                # 儲存為 AVIF 格式
                save_kwargs = {
                    'format': 'AVIF',
                    'quality': quality
                }
                
                # 如果支援 speed 參數，則加入
                try:
                    img.save(output_path, speed=speed, **save_kwargs)
                except TypeError:
                    # 如果不支援 speed 參數，則使用基本參數
                    img.save(output_path, **save_kwargs)
                
                print(f"✅ 成功轉換: {source_path.name} -> {output_filename}")
                return True
                
        except Exception as e:
            print(f"❌ 轉換失敗 {source_path.name}: {str(e)}")
            return False
    
    def convert_all(self, quality=80, speed=6):
        """
        轉換來源目錄中的所有圖片
        
        Args:
            quality (int): 壓縮品質 (0-100，預設80)
            speed (int): 編碼速度 (0-10，預設6)
        
        Returns:
            dict: 轉換結果統計
        """
        image_files = self.get_image_files()
        
        if not image_files:
            print("⚠️  來源目錄中沒有找到支援的圖片檔案")
            print(f"支援的格式: {', '.join(self.supported_formats)}")
            return {'total': 0, 'success': 0, 'failed': 0}
        
        print(f"🔍 找到 {len(image_files)} 個圖片檔案")
        print(f"📁 來源目錄: {self.source_dir}")
        print(f"📁 目標目錄: {self.target_dir}")
        print(f"⚙️  品質設定: {quality}, 速度設定: {speed}")
        print("-" * 50)
        
        success_count = 0
        failed_count = 0
        
        for image_file in image_files:
            if self.convert_to_avif(image_file, quality, speed):
                success_count += 1
            else:
                failed_count += 1
        
        print("-" * 50)
        print(f"📊 轉換完成: 成功 {success_count} 個，失敗 {failed_count} 個")
        
        return {
            'total': len(image_files),
            'success': success_count,
            'failed': failed_count
        }

def check_avif_support():
    """檢查系統是否支援 AVIF 格式"""
    try:
        if 'AVIF' in Image.registered_extensions().values():
            print("✅ 系統支援 AVIF 格式")
            return True
        else:
            print("❌ 系統不支援 AVIF 格式")
            print("💡 請嘗試以下解決方案：")
            print("   1. 更新 Pillow: pip install --upgrade Pillow")
            print("   2. 安裝支援 AVIF 的 Pillow 版本")
            print("   3. 使用 conda: conda install pillow-avif")
            return False
    except Exception as e:
        print(f"❌ 檢查 AVIF 支援時發生錯誤: {str(e)}")
        return False

def check_heif_support():
    """檢查系統是否支援 HEIF 格式"""
    if HEIF_SUPPORT:
        print("✅ 系統支援 HEIF/HEIC 格式")
        return True
    else:
        print("⚠️  系統不支援 HEIF/HEIC 格式")
        print("💡 如需支援 HEIC 檔案，請安裝: pip install pillow-heif")
        return False

def main():
    """主程式入口"""
    print("🖼️  AVIF 轉檔程式")
    print("=" * 50)
    
    # 檢查 AVIF 支援
    if not check_avif_support():
        print("\n⚠️  程式無法繼續執行，請先解決 AVIF 支援問題")
        return
    
    # 檢查 HEIF 支援
    check_heif_support()
    print()
    
    # 建立轉檔器實例
    converter = AVIFConverter()
    
    # 執行轉換
    result = converter.convert_all()
    
    if result['total'] > 0:
        if result['failed'] == 0:
            print("🎉 所有圖片轉換成功！")
        else:
            print("⚠️  部分圖片轉換失敗，請檢查錯誤訊息")
            if not HEIF_SUPPORT:
                print("💡 如需轉換 HEIC 檔案，請執行: pip install pillow-heif")
    else:
        print("💡 請將圖片檔案放入 'source' 目錄中")

if __name__ == "__main__":
    main()

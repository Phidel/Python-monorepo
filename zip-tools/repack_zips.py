import zipfile
import os
import shutil
import sys
from pathlib import Path


def get_root_folder(zip_path: str) -> str | None:
    """
    Проверяет, содержит ли ZIP-архив ровно одну корневую папку 
    и не содержит ли файлов в самом корне.
    Возвращает имя этой папки или None.
    """
    with zipfile.ZipFile(zip_path, 'r') as zf:
        entries = zf.namelist()
        if not entries:
            return None
        
        root_folders = set()
        has_root_level_entry = False
        
        for entry in entries:
            parts = entry.split('/')
            if parts[0]:  # Игнорируем пустые строки
                root_folders.add(parts[0])
            
            # Если в имени нет '/', значит файл лежит в корне архива
            if '/' not in entry:
                has_root_level_entry = True
                
        # Условие: ровно одна корневая папка и нет файлов в самом корне
        if len(root_folders) == 1 and not has_root_level_entry:
            return list(root_folders)[0]
            
        return None


def repack_zip_file(zip_path: str, compresslevel: int = 5) -> None:
    """
    Перепаковывает ZIP-файл, удаляя лишнюю корневую папку.
    compresslevel: 0–9 (9 = максимальное сжатие)
    """
    print(f"Processing: {zip_path}")
    
    root_folder = get_root_folder(zip_path)
    if not root_folder:
        print(" ✓ No root folder found, skipping")
        return
        
    print(f" ✓ Root folder detected: '{root_folder}'")
    
    # Используем временный файл, чтобы избежать проблем с чтением и записью одновременно
    temp_zip_path = zip_path + ".tmp"
    
    try:
        with zipfile.ZipFile(zip_path, 'r') as original_zip:
            # Создаем новый архив с тем же методом сжатия, что и у оригинала
            with zipfile.ZipFile(temp_zip_path, 'w', compression=original_zip.compression) as new_zip:
                
                # Сохраняем глобальный комментарий архива
                if original_zip.comment:
                    new_zip.comment = original_zip.comment
                for item in original_zip.infolist():
                    new_name = item.filename
                    
                    # Удаляем префикс корневой папки
                    if new_name.startswith(root_folder + "/"):
                        new_name = new_name[len(root_folder) + 1:]
                    
                    # Если имя стало пустым (это была сама корневая папка), пропускаем
                    if not new_name:
                        continue
                    
                    # Создаём новый ZipInfo и максимально полно копируем метаданные
                    new_info = zipfile.ZipInfo(filename=new_name, date_time=item.date_time)
                    
                    # Критично для сохранения точных timestamps:
                    new_info.extra = item.extra
                    
                    # Остальные важные поля
                    new_info.comment = item.comment
                    new_info.compress_type = item.compress_type
                    new_info.create_system = item.create_system
                    new_info.create_version = item.create_version
                    new_info.extract_version = item.extract_version
                    new_info.flag_bits = item.flag_bits
                    new_info.external_attr = item.external_attr
                    new_info.internal_attr = item.internal_attr
                    new_info.volume = item.volume
                    
                    # === задаём уровень сжатия ===

                    if item.compress_type in (zipfile.ZIP_DEFLATED, zipfile.ZIP_BZIP2):
                        new_info._compresslevel = compresslevel
                    
                    if item.is_dir():
                        # Для папок записываем пустые данные
                        new_zip.writestr(new_info, b'')
                    else:
                        # Потоковое копирование данных для экономии памяти
                        with original_zip.open(item) as src:
                            with new_zip.open(new_info, 'w') as dst:
                                shutil.copyfileobj(src, dst)
        
        # Формируем путь для резервной копии
        if zip_path.lower().endswith('.zip'):
            backup_path = zip_path[:-4] + '.backup.zip'
        else:
            backup_path = zip_path + '.backup.zip'
            
        # Перемещаем оригинал в бэкап, а временный файл делаем основным
        shutil.move(zip_path, backup_path)
        shutil.move(temp_zip_path, zip_path)
        
        print(f" ✓ Repacked successfully (backup: {os.path.basename(backup_path)})")
        
    except Exception as e:
        print(f" ✗ Error processing {zip_path}: {e}")
        # Очищаем временный файл в случае ошибки
        if os.path.exists(temp_zip_path):
            os.remove(temp_zip_path)


def main():
    """
    Обработка аргументов командной строки.
    Можно передать конкретный файл или директорию для обработки всех .zip файлов в ней.
    """
    if len(sys.argv) < 2:
        print("Usage: python repack_zips.py <path_to_zip_or_directory> [compresslevel]")
        print("  compresslevel: 0-9 (default: 5)")
        print("Example: python repack_zips.py ./my_archives/ 9")
        sys.exit(1)
        
    target_path = sys.argv[1]
    compresslevel = 5
    if len(sys.argv) >= 3:
        try:
            compresslevel = int(sys.argv[2])
            if not 0 <= compresslevel <= 9:
                raise ValueError
        except ValueError:
            print("Error: compresslevel must be an integer from 0 to 9")
            sys.exit(1)
    
    path = Path(target_path)
    
    if path.is_file() and path.suffix.lower() == '.zip':
        repack_zip_file(str(path), compresslevel)
    elif path.is_dir():
        zip_files = list(path.rglob('*.zip'))
        if not zip_files:
            print("No .zip files found in the specified directory.")
            return
            
        print(f"Found {len(zip_files)} ZIP file(s). Processing with compresslevel={compresslevel}...\n")
        for zip_file in zip_files:
            repack_zip_file(str(zip_file), compresslevel)
    else:
        print(f"Error: '{target_path}' is not a valid .zip file or directory.")
        sys.exit(1)


if __name__ == "__main__":
    main()
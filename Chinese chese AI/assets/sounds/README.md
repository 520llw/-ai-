# 音乐文件目录

请将背景音乐文件放在此目录下。

## 支持格式
- MP3
- OGG
- WAV

## 使用方法

1. 将音乐文件（如 `bg_music_1.mp3`）放入此目录
2. 在 `templates/index.html` 中的 `musicList` 数组中添加路径：
   ```javascript
   const musicList = [
       '/static/sounds/bg_music_1.mp3',
       '/static/sounds/bg_music_2.mp3',
   ];
   ```

## 推荐音乐
- 中国传统音乐
- 轻音乐
- 古典音乐
- 适合作为背景音乐的舒缓曲目


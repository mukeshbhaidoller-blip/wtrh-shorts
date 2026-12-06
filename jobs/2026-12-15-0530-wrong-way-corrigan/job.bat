@echo off
title Claude upload job 2026-12-15-0530-wrong-way-corrigan
cd /d "%~dp0"
if exist share.mp4 (echo RENDER_OK > result.txt) else (echo RENDER_FAILED > result.txt)
if exist share.mp4 if exist "D:\Ai Video Edit\_claude\qa\qa.mjs" node "D:\Ai Video Edit\_claude\qa\qa.mjs" "%~dp0." > qa-log.txt 2>&1
if exist share.mp4 if exist meta.json if not exist qa-block.txt node "D:\Ai Video Edit\_claude\uploader\upload.mjs" "%~dp0meta.json" > upload-log.txt 2>&1
if exist final.mp4 echo ok > "..\2026-12-11-0900-hi-wrong-way-corrigan\ready.txt"

# CloudStream 4.9.1 per Android 5 (API 21)

Build patchata di CloudStream 4.9.1 per TV/dispositivi Android 5, testata su Philips 40PUT6400/12.
Package: com.alemontax.cloudstream — APK: CloudStream_Ale_4.9.1_FIX66_TV.apk
MD5: 381c0500c43c5da12530084dcd797c58

Funziona: home, repository, ricerca, copertine, player, La7/GuardaPlay (Cronet), torrent/Torrentio.

## Come è fatta
- APK ufficiale 4.9.1 decompilato (apktool), minSdk 23->21, patch smali per tutte le API 23+ chiamate a runtime (network, drawable, Compose, Media3, notifiche, ecc.)
- Cronet 119 completo (embedded+api+common+fallback) aggiunto come classes10.dex + libcronet nativa: cronet119_classes10.dex
- Torrent: torrentserver ufficiale ricompilato con gomobile -androidapi 21 (la lib stock è API23: DT_GNU_HASH only + __register_atfork, crasha su Android 5): torrent_libgojni_android21/
- libmedia3ext/libmediainfo: aggiunto DT_HASH con add_dt_hash.py
- Certificati SSL ignorati (store certificati Android 5 scaduto)
- Auto-restore backup da /sdcard/CS3_Backup_*.txt al primo avvio
- DNS: non usare Cloudflare DoH su TV senza IPv6, scegliere da impostazioni

## Ricostruire
apktool b dec491 -> aggiungere cronet dex come classes10.dex -> zipalign -> firmare -> rimuovere lib/x86* per TV ARM -> riallineare e rifirmare.

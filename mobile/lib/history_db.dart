import 'package:path/path.dart' as p;
import 'package:sqflite/sqflite.dart';

import 'models.dart';

/// Riwayat scan lokal (tanpa akun/server, sesuai keputusan arsitektur).
class HistoryDb {
  static Database? _db;

  static Future<Database> _database() async {
    _db ??= await _open();
    return _db!;
  }

  static Future<Database> _open() async {
    final dbPath = await getDatabasesPath();
    final path = p.join(dbPath, 'scan_history.db');
    return openDatabase(
      path,
      version: 1,
      onCreate: (db, version) => db.execute('''
        CREATE TABLE scans (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          image_path TEXT NOT NULL,
          label TEXT NOT NULL,
          confidence TEXT,
          info_json TEXT NOT NULL,
          raw TEXT NOT NULL,
          created_at TEXT NOT NULL
        )
      '''),
    );
  }

  static Future<int> insertScan(ScanRecord record) async {
    final db = await _database();
    return db.insert('scans', record.toMap());
  }

  static Future<List<ScanRecord>> getAllScans() async {
    final db = await _database();
    final rows = await db.query('scans', orderBy: 'created_at DESC');
    return rows.map(ScanRecord.fromMap).toList();
  }

  static Future<void> deleteScan(int id) async {
    final db = await _database();
    await db.delete('scans', where: 'id = ?', whereArgs: [id]);
  }
}

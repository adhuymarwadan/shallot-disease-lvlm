import 'dart:io';
import 'package:flutter/material.dart';

import '../disease_style.dart';
import '../history_db.dart';
import '../models.dart';
import 'result_screen.dart';

class HistoryScreen extends StatefulWidget {
  const HistoryScreen({super.key});

  @override
  State<HistoryScreen> createState() => _HistoryScreenState();
}

class _HistoryScreenState extends State<HistoryScreen> {
  List<ScanRecord> _records = [];
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    final records = await HistoryDb.getAllScans();
    setState(() {
      _records = records;
      _loading = false;
    });
  }

  String _formatDate(String iso) {
    // "2026-08-02T16:54:21.123" -> "02/08/2026 16:54"
    try {
      final dt = DateTime.parse(iso);
      String two(int n) => n.toString().padLeft(2, '0');
      return '${two(dt.day)}/${two(dt.month)}/${dt.year} ${two(dt.hour)}:${two(dt.minute)}';
    } catch (_) {
      return iso;
    }
  }

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return Scaffold(
      appBar: AppBar(title: const Text('Riwayat Scan')),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : _records.isEmpty
              ? Center(
                  child: Column(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      Icon(Icons.eco_outlined, size: 64, color: scheme.outline),
                      const SizedBox(height: 12),
                      Text('Belum ada riwayat scan.',
                          style: Theme.of(context)
                              .textTheme
                              .bodyMedium
                              ?.copyWith(color: scheme.outline)),
                    ],
                  ),
                )
              : ListView.separated(
                  padding: const EdgeInsets.all(16),
                  itemCount: _records.length,
                  separatorBuilder: (_, __) => const SizedBox(height: 10),
                  itemBuilder: (context, i) {
                    final r = _records[i];
                    final style = styleFor(r.label);
                    return Dismissible(
                      key: ValueKey(r.id),
                      direction: DismissDirection.endToStart,
                      background: Container(
                        decoration: BoxDecoration(
                          color: scheme.errorContainer,
                          borderRadius: BorderRadius.circular(16),
                        ),
                        alignment: Alignment.centerRight,
                        padding: const EdgeInsets.only(right: 20),
                        child: Icon(Icons.delete_outline, color: scheme.onErrorContainer),
                      ),
                      onDismissed: (_) {
                        HistoryDb.deleteScan(r.id!);
                        setState(() => _records.removeAt(i));
                      },
                      child: Card(
                        child: ListTile(
                          contentPadding: const EdgeInsets.all(10),
                          leading: ClipRRect(
                            borderRadius: BorderRadius.circular(10),
                            child: Image.file(File(r.imagePath),
                                width: 52, height: 52, fit: BoxFit.cover),
                          ),
                          title: Row(
                            children: [
                              Icon(style.icon, size: 16, color: style.color),
                              const SizedBox(width: 6),
                              Expanded(
                                child: Text(r.label,
                                    style: const TextStyle(fontWeight: FontWeight.w600)),
                              ),
                            ],
                          ),
                          subtitle: Text(_formatDate(r.createdAt)),
                          onTap: () => Navigator.push(
                            context,
                            MaterialPageRoute(builder: (_) => ResultScreen(record: r)),
                          ),
                        ),
                      ),
                    );
                  },
                ),
    );
  }
}

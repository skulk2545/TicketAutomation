import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:frontend/features/auth/auth_provider.dart';
import 'package:frontend/features/tickets/tickets_provider.dart';
import 'package:frontend/features/tickets/create_ticket_dialog.dart';
import 'package:frontend/features/tickets/ticket_detail_screen.dart';
import 'package:frontend/features/chat/chat_assistant_panel.dart';

class DashboardScreen extends ConsumerWidget {
  const DashboardScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final ticketsState = ref.watch(ticketsProvider);
    final authState = ref.watch(authProvider);

    return Scaffold(
      appBar: AppBar(
        title: const Text('Enterprise Ticket Operations Control Center'),
        backgroundColor: Theme.of(context).colorScheme.primary,
        foregroundColor: Colors.white,
        actions: [
          Center(child: Text('Logged in as: ${authState.user?.fullName} (${authState.user?.role})')),
          const SizedBox(width: 16),
          IconButton(
            icon: const Icon(Icons.logout),
            onPressed: () {
              ref.read(authProvider.notifier).logout();
            },
          ),
        ],
      ),
      body: Row(
        children: [
          // Main Content
          Expanded(
            child: Padding(
              padding: const EdgeInsets.all(24.0),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      Text('System Incident Management', style: Theme.of(context).textTheme.headlineMedium),
                      ElevatedButton.icon(
                        icon: const Icon(Icons.add),
                        label: const Text('Submit Ticket'),
                        onPressed: () {
                          showDialog(
                            context: context,
                            builder: (context) => const CreateTicketDialog(),
                          );
                        },
                      ),
                    ],
                  ),
                  const SizedBox(height: 24),
                  // Simple Stats Ribbon
                  Row(
                    children: [
                      _buildStatCard('Total Tickets', ticketsState.tickets.length.toString(), Colors.blue),
                      const SizedBox(width: 16),
                      _buildStatCard(
                        'Open',
                        ticketsState.tickets.where((t) => t.status != 'Closed' && t.status != 'Resolved').length.toString(),
                        Colors.orange,
                      ),
                      const SizedBox(width: 16),
                      _buildStatCard(
                        'Resolved',
                        ticketsState.tickets.where((t) => t.status == 'Resolved').length.toString(),
                        Colors.green,
                      ),
                    ],
                  ),
                  const SizedBox(height: 24),
                  // Tickets Table
                  Expanded(
                    child: Card(
                      child: ticketsState.isLoading
                          ? const Center(child: CircularProgressIndicator())
                          : ListView.separated(
                              itemCount: ticketsState.tickets.length,
                              separatorBuilder: (context, index) => const Divider(),
                              itemBuilder: (context, index) {
                                final ticket = ticketsState.tickets[index];
                                return ListTile(
                                  title: Text(ticket.title, style: const TextStyle(fontWeight: FontWeight.bold)),
                                  subtitle: Text('ID: #${ticket.id} | Category: ${ticket.category ?? 'AI Triaging...'} | Priority: ${ticket.priority}'),
                                  trailing: Icon(Icons.chevron_right),
                                  onTap: () {
                                    Navigator.push(
                                      context,
                                      MaterialPageRoute(
                                        builder: (context) => TicketDetailScreen(ticket: ticket),
                                      ),
                                    );
                                  },
                                );
                              },
                            ),
                    ),
                  ),
                ],
              ),
            ),
          ),
          // Sidebar Chat Assistant
          const ChatAssistantPanel(),
        ],
      ),
    );
  }

  Widget _buildStatCard(String title, String val, Color color) {
    return Expanded(
      child: Card(
        child: Container(
          padding: const EdgeInsets.all(24),
          decoration: BoxDecoration(
            border: Border(left: BorderSide(color: color, width: 4)),
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(title, style: const TextStyle(color: Colors.grey, fontWeight: FontWeight.bold)),
              const SizedBox(height: 8),
              Text(val, style: const TextStyle(fontSize: 28, fontWeight: FontWeight.bold)),
            ],
          ),
        ),
      ),
    );
  }
}

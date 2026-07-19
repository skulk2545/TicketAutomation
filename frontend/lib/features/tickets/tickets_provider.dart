import 'dart:convert';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:frontend/core/network/api_client.dart';
import 'package:frontend/features/tickets/ticket_model.dart';

class TicketsState {
  final List<TicketModel> tickets;
  final bool isLoading;
  final String? error;

  TicketsState({this.tickets = const [], this.isLoading = false, this.error});

  TicketsState copyWith({List<TicketModel>? tickets, bool? isLoading, String? error}) {
    return TicketsState(
      tickets: tickets ?? this.tickets,
      isLoading: isLoading ?? this.isLoading,
      error: error ?? this.error,
    );
  }
}

class TicketsNotifier extends StateNotifier<TicketsState> {
  final ApiClient _client = ApiClient();

  TicketsNotifier() : super(TicketsState()) {
    fetchTickets();
  }

  Future<void> fetchTickets() async {
    state = state.copyWith(isLoading: true, error: null);
    try {
      final response = await _client.get('/tickets');
      if (response.statusCode == 200) {
        final List<dynamic> data = jsonDecode(response.body);
        final list = data.map((json) => TicketModel.fromJson(json)).toList();
        state = TicketsState(tickets: list);
      } else {
        state = state.copyWith(isLoading: false, error: 'Failed to fetch tickets');
      }
    } catch (e) {
      state = state.copyWith(isLoading: false, error: e.toString());
    }
  }

  Future<bool> createTicket(String title, String description) async {
    try {
      final response = await _client.post('/tickets', {
        'title': title,
        'description': description,
      });
      if (response.statusCode == 201 || response.statusCode == 200) {
        fetchTickets();
        return true;
      }
      return false;
    } catch (e) {
      return false;
    }
  }
}

final ticketsProvider = StateNotifierProvider<TicketsNotifier, TicketsState>((ref) {
  return TicketsNotifier();
});

import 'dart:convert';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:frontend/core/network/api_client.dart';

class ChatState {
  final List<Map<String, String>> messages;
  final bool isLoading;

  ChatState({this.messages = const [], this.isLoading = false});

  ChatState copyWith({List<Map<String, String>>? messages, bool? isLoading}) {
    return ChatState(
      messages: messages ?? this.messages,
      isLoading: isLoading ?? this.isLoading,
    );
  }
}

class ChatNotifier extends StateNotifier<ChatState> {
  final ApiClient _client = ApiClient();

  ChatNotifier() : super(ChatState());

  Future<void> sendMessage(String text) async {
    final updatedMessages = List<Map<String, String>>.from(state.messages)
      ..add({'role': 'user', 'content': text});
    
    state = state.copyWith(messages: updatedMessages, isLoading: true);
    
    try {
      final response = await _client.get('/chat?message=${Uri.encodeComponent(text)}');
      if (response.statusCode == 200) {
        final reply = jsonDecode(response.body)['reply'] ?? 'No reply received.';
        state = state.copyWith(
          messages: List<Map<String, String>>.from(state.messages)
            ..add({'role': 'assistant', 'content': reply}),
          isLoading: false
        );
      } else {
        state = state.copyWith(
          messages: List<Map<String, String>>.from(state.messages)
            ..add({'role': 'assistant', 'content': 'Error fetching troubleshooting steps.'}),
          isLoading: false
        );
      }
    } catch (e) {
      state = state.copyWith(
        messages: List<Map<String, String>>.from(state.messages)
          ..add({'role': 'assistant', 'content': 'Connection failed.'}),
        isLoading: false
      );
    }
  }
}

final chatProvider = StateNotifierProvider<ChatNotifier, ChatState>((ref) {
  return ChatNotifier();
});

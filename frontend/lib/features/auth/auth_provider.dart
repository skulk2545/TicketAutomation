import 'dart:convert';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:frontend/core/network/api_client.dart';

class AuthUser {
  final int id;
  final String email;
  final String fullName;
  final String role;

  AuthUser({required this.id, required this.email, required this.fullName, required this.role});

  factory AuthUser.fromJson(Map<String, dynamic> json) {
    return AuthUser(
      id: json['id'],
      email: json['email'],
      fullName: json['full_name'],
      role: json['role'],
    );
  }
}

class AuthState {
  final AuthUser? user;
  final String? error;
  final bool isLoading;

  AuthState({this.user, this.error, this.isLoading = false});

  AuthState copyWith({AuthUser? user, String? error, bool? isLoading}) {
    return AuthState(
      user: user ?? this.user,
      error: error ?? this.error,
      isLoading: isLoading ?? this.isLoading,
    );
  }
}

class AuthNotifier extends StateNotifier<AuthState> {
  final ApiClient _client = ApiClient();

  AuthNotifier() : super(AuthState()) {
    _loadUser();
  }

  Future<void> _loadUser() async {
    await _client.init();
    // Simple load logic if token already active
  }

  Future<bool> login(String email, String password) async {
    state = state.copyWith(isLoading: true, error: null);
    try {
      final response = await _client.postForm('/auth/login', {
        'username': email,
        'password': password,
      });

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        final token = data['access_token'];
        await _client.saveToken(token);
        
        final user = AuthUser.fromJson(data['user']);
        state = AuthState(user: user);
        return true;
      } else {
        final err = jsonDecode(response.body)['detail'] ?? 'Login failed';
        state = AuthState(error: err.toString());
        return false;
      }
    } catch (e) {
      state = AuthState(error: 'Connection error: ${e.toString()}');
      return false;
    }
  }

  Future<void> logout() async {
    await _client.clearToken();
    state = AuthState();
  }
}

final authProvider = StateNotifierProvider<AuthNotifier, AuthState>((ref) {
  return AuthNotifier();
});

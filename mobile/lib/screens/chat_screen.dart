import 'package:flutter/material.dart';
import '../api.dart';
import '../theme.dart';

/// Assistant CityFlow : chatbot branche sur le service ai (regles + RAG).
class ChatScreen extends StatefulWidget {
  const ChatScreen({super.key});
  @override
  State<ChatScreen> createState() => _ChatScreenState();
}

class _Msg {
  final String text;
  final bool me;
  _Msg(this.text, this.me);
}

class _ChatScreenState extends State<ChatScreen> {
  final _ctrl = TextEditingController();
  final _scroll = ScrollController();
  final List<_Msg> _msgs = [
    _Msg("Bonjour, je suis l'assistant CityFlow. Comment puis-je t'aider ?", false),
  ];
  bool _sending = false;

  static const _suggestions = [
    'Comment debloquer un velo ?',
    'Quels sont les tarifs ?',
    'Trouver une station proche',
    'Comment terminer un trajet ?',
  ];

  void _scrollDown() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (_scroll.hasClients) {
        _scroll.animateTo(_scroll.position.maxScrollExtent,
            duration: const Duration(milliseconds: 250), curve: Curves.easeOut);
      }
    });
  }

  Future<void> _send(String text) async {
    text = text.trim();
    if (text.isEmpty || _sending) return;
    setState(() {
      _msgs.add(_Msg(text, true));
      _sending = true;
      _ctrl.clear();
    });
    _scrollDown();
    try {
      final reply = await Api.instance.aiChat(text);
      if (!mounted) return;
      setState(() => _msgs.add(_Msg(reply.isEmpty ? '...' : reply, false)));
    } catch (_) {
      if (!mounted) return;
      setState(() => _msgs.add(_Msg(
          "Je n'arrive pas a joindre l'assistant. Verifie que le service ai tourne.", false)));
    } finally {
      if (mounted) setState(() => _sending = false);
      _scrollDown();
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Column(children: [
        // En-tete degrade
        Container(
          width: double.infinity,
          padding: EdgeInsets.fromLTRB(20, MediaQuery.of(context).padding.top + 16, 20, 18),
          decoration: const BoxDecoration(
              gradient: brandGradient,
              borderRadius: BorderRadius.vertical(bottom: Radius.circular(26))),
          child: Row(children: [
            Container(
              padding: const EdgeInsets.all(10),
              decoration: BoxDecoration(
                  color: Colors.white.withOpacity(0.18),
                  borderRadius: BorderRadius.circular(14)),
              child: const Icon(Icons.smart_toy_outlined, color: Colors.white),
            ),
            const SizedBox(width: 12),
            Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              const Text('Assistant CityFlow',
                  style: TextStyle(color: Colors.white, fontSize: 18, fontWeight: FontWeight.w800)),
              Row(children: [
                Container(width: 8, height: 8, decoration: const BoxDecoration(color: kEco, shape: BoxShape.circle)),
                const SizedBox(width: 6),
                Text('En ligne', style: TextStyle(color: Colors.white.withOpacity(0.9), fontSize: 12)),
              ]),
            ]),
          ]),
        ),
        // Fil de discussion
        Expanded(
          child: ListView.builder(
            controller: _scroll,
            padding: const EdgeInsets.fromLTRB(16, 16, 16, 8),
            itemCount: _msgs.length + (_sending ? 1 : 0),
            itemBuilder: (_, i) {
              if (_sending && i == _msgs.length) return _typing();
              return _bubble(_msgs[i]);
            },
          ),
        ),
        // Suggestions (seulement au debut)
        if (_msgs.length <= 1)
          SizedBox(
            height: 42,
            child: ListView(
              scrollDirection: Axis.horizontal,
              padding: const EdgeInsets.symmetric(horizontal: 12),
              children: [
                for (final s in _suggestions)
                  Padding(
                    padding: const EdgeInsets.symmetric(horizontal: 4),
                    child: ActionChip(
                      label: Text(s, style: const TextStyle(fontSize: 12.5)),
                      backgroundColor: Colors.white,
                      side: const BorderSide(color: Color(0xFFE4E2EE)),
                      onPressed: () => _send(s),
                    ),
                  ),
              ],
            ),
          ),
        // Barre de saisie
        Container(
          padding: EdgeInsets.fromLTRB(12, 8, 12, MediaQuery.of(context).padding.bottom + 10),
          decoration: const BoxDecoration(color: Colors.white),
          child: Row(children: [
            Expanded(
              child: TextField(
                controller: _ctrl,
                textInputAction: TextInputAction.send,
                onSubmitted: _send,
                decoration: InputDecoration(
                  hintText: 'Pose ta question...',
                  filled: true,
                  fillColor: const Color(0xFFF4F3FA),
                  contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
                  border: OutlineInputBorder(
                      borderRadius: BorderRadius.circular(24), borderSide: BorderSide.none),
                ),
              ),
            ),
            const SizedBox(width: 8),
            GestureDetector(
              onTap: () => _send(_ctrl.text),
              child: Container(
                width: 48, height: 48,
                decoration: const BoxDecoration(gradient: brandGradient, shape: BoxShape.circle),
                child: const Icon(Icons.send_rounded, color: Colors.white, size: 22),
              ),
            ),
          ]),
        ),
      ]),
    );
  }

  Widget _bubble(_Msg m) {
    return Align(
      alignment: m.me ? Alignment.centerRight : Alignment.centerLeft,
      child: Container(
        margin: const EdgeInsets.symmetric(vertical: 5),
        padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
        constraints: BoxConstraints(maxWidth: MediaQuery.of(context).size.width * 0.78),
        decoration: BoxDecoration(
          gradient: m.me ? brandGradient : null,
          color: m.me ? null : Colors.white,
          borderRadius: BorderRadius.only(
            topLeft: const Radius.circular(18),
            topRight: const Radius.circular(18),
            bottomLeft: Radius.circular(m.me ? 18 : 4),
            bottomRight: Radius.circular(m.me ? 4 : 18),
          ),
          boxShadow: [softShadow],
        ),
        child: Text(m.text,
            style: TextStyle(color: m.me ? Colors.white : kInk, fontSize: 14, height: 1.35)),
      ),
    );
  }

  Widget _typing() {
    return Align(
      alignment: Alignment.centerLeft,
      child: Container(
        margin: const EdgeInsets.symmetric(vertical: 5),
        padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
        decoration: BoxDecoration(
            color: Colors.white,
            borderRadius: BorderRadius.circular(18),
            boxShadow: [softShadow]),
        child: const SizedBox(
          width: 36,
          child: Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
            _Dot(0), _Dot(200), _Dot(400),
          ]),
        ),
      ),
    );
  }
}

class _Dot extends StatefulWidget {
  final int delayMs;
  const _Dot(this.delayMs);
  @override
  State<_Dot> createState() => _DotState();
}

class _DotState extends State<_Dot> with SingleTickerProviderStateMixin {
  late final AnimationController _c =
      AnimationController(vsync: this, duration: const Duration(milliseconds: 900))..repeat();
  @override
  void dispose() {
    _c.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return AnimatedBuilder(
      animation: _c,
      builder: (_, __) {
        final t = ((_c.value * 1000 - widget.delayMs) % 900) / 900.0;
        final o = 0.3 + 0.7 * (t < 0.5 ? t * 2 : (1 - t) * 2);
        return Container(
          width: 8, height: 8,
          decoration: BoxDecoration(color: kBrand.withOpacity(o.clamp(0.3, 1.0)), shape: BoxShape.circle),
        );
      },
    );
  }
}

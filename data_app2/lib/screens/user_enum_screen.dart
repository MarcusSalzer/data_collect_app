import 'package:data_app2/app_state.dart';
import 'package:data_app2/screens/user_enum_edit_screen.dart';
import 'package:data_app2/view_models/user_enum_index_vm.dart';
import 'package:material_ui/material_ui.dart';
import 'package:provider/provider.dart';

class _Body extends StatelessWidget {
  const _Body();
  @override
  Widget build(BuildContext context) {
    final indexVm = context.watch<UserEnumIndexVm>();

    final items = indexVm.enums;
    if (items == null) {
      return Center(child: Text("Loading..."));
    }
    if (items.isEmpty) {
      return Center(child: Text("No enums"));
    }
    return ListView.builder(
      itemCount: items.length,
      itemBuilder: (context, i) {
        final rec = items[i];
        final vals = indexVm.vmap[rec.id];
        return ListTile(
          title: Text(rec.name),
          subtitle: (vals == null)
              ? Text(
                  "No values",
                  style: TextStyle(color: Colors.grey),
                )
              : Text(vals.map((v) => v.name).join(", ")),
          onTap: () {
            Navigator.of(context)
                .push(
                  MaterialPageRoute(
                    builder: (_) => UserEnumEditScreen(context.read<AppState>().db, rec),
                  ),
                )
                .then((_) {
                  if (context.mounted) {
                    // Reload data after possible edits
                    context.read<UserEnumIndexVm>().load();
                  }
                });
          },
        );
      },
    );
  }
}

class UserEnumScreen extends StatelessWidget {
  const UserEnumScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return ChangeNotifierProvider(
      create: (ctxCreate) {
        final app = ctxCreate.read<AppState>();
        return UserEnumIndexVm(app.db.userEnums, app.db.userEnumValues)..load();
      },
      child: Scaffold(
        appBar: AppBar(
          title: Builder(
            builder: (context) {
              final count = context.watch<UserEnumIndexVm>().enums?.length;
              return Text("Enums ($count)");
            },
          ),
        ),
        body: _Body(),
        floatingActionButton: Builder(
          builder: (context) {
            return FloatingActionButton(
              onPressed: () {
                Navigator.of(context)
                    .push(
                      MaterialPageRoute(
                        builder: (_) => UserEnumEditScreen(context.read<AppState>().db, null),
                      ),
                    )
                    .then((_) {
                      if (context.mounted) {
                        // Reload data after possible edits
                        context.read<UserEnumIndexVm>().load();
                      }
                    });
              },
              child: Icon(Icons.add),
            );
          },
        ),
      ),
    );
  }
}

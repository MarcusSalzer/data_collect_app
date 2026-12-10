import 'package:data_app2/app_state.dart';
import 'package:data_app2/data/evt_cat.dart';
import 'package:data_app2/screens/events/cat_members_screen.dart';
import 'package:data_app2/view_models/evt_cat_detail_vm.dart';
import 'package:data_app2/widgets/color_defaults_palette.dart';
import 'package:data_app2/widgets/edit_scaffold.dart';
import 'package:material_ui/material_ui.dart';
import 'package:provider/provider.dart';

class EvtCatDetailScreen extends StatelessWidget {
  const EvtCatDetailScreen(this.stored, {super.key});

  final EvtCatRec? stored;

  @override
  Widget build(BuildContext context) {
    return ChangeNotifierProvider(
      create: (_) => EvtCatDetailVm(stored, context.read<AppState>().db),
      child: Consumer<EvtCatDetailVm>(
        builder: (context, vm, _) {
          return EditScaffoldForVm<EvtCatRec>(
            title: stored == null ? "New Category" : "Edit Category",
            vm: vm,
            body: _EditForm(vm),
          );
        },
      ),
    );
  }
}

class _EditForm extends StatelessWidget {
  final EvtCatDetailVm vm;

  const _EditForm(this.vm);

  @override
  Widget build(BuildContext context) {
    final storedCat = vm.stored;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      spacing: 12,
      children: [
        TextFormField(
          decoration: const InputDecoration(labelText: "Name"),
          onChanged: vm.updateName,
          initialValue: vm.draft.name,
        ),
        ElevatedButton(
          onPressed: () {
            Navigator.of(context).push(
              MaterialPageRoute(
                builder: (context) => ColorDefaultsPalette(selected: vm.draft.color, onColorSelected: vm.updateColor),
              ),
            );
          },
          child: Text(
            "Color: ${vm.draft.color.toARGB32()}",
            style: TextStyle(color: vm.draft.color, fontWeight: FontWeight.bold),
          ),
        ),
        if (vm.isDefault) Text("This is the default category"),
        if (storedCat != null)
          TextButton(
            onPressed: () {
              Navigator.of(context)
                  .push(
                    MaterialPageRoute(
                      builder: (context) => CatMembersScreen(storedCat),
                    ),
                  )
                  .then(
                    (value) {
                      // reload
                      vm.reload();
                    },
                  );
            },
            child: Text("Category members"),
          ),
      ],
    );
  }
}

import 'package:data_app2/view_models/generic_selection_vm.dart';
import 'package:material_ui/material_ui.dart';
import 'package:provider/provider.dart';

/// Dynamic Floating action button with actions for (non)empty selections
/// Needs an [GenericSelectionVm] in context
class SelectionFab<T> extends StatelessWidget {
  final String actionSelectedName;
  final void Function(Set<int>) actionSelected;
  final void Function() actionEmpty;

  const SelectionFab({
    required this.actionSelectedName,
    required this.actionSelected,
    required this.actionEmpty,
    super.key,
  });

  @override
  Widget build(BuildContext context) {
    return Consumer<GenericSelectionVm<T>>(
      builder: (context, selVM, child) {
        // special selection FAB
        if (selVM.anySelected) {
          return FloatingActionButton.extended(
            icon: const Icon(Icons.analytics),
            label: Text('$actionSelectedName (${selVM.selected.length})'),
            onPressed: () {
              actionSelected(selVM.selected);
            },
          );
        }
        // default FAB
        return FloatingActionButton(
          child: const Icon(Icons.add),
          onPressed: () {
            actionEmpty();
          },
        );
      },
    );
  }
}

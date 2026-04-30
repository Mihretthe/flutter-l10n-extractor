import * as vscode from 'vscode';
import { execFile } from 'child_process';
import * as path from 'path';

export function activate(context: vscode.ExtensionContext) {
  console.log('L10N Extractor Activated');

  const disposable = vscode.commands.registerCommand(
    'flutterL10n.extract',
    () => {
      const workspaceFolder = vscode.workspace.workspaceFolders?.[0];

      if (!workspaceFolder) {
        vscode.window.showErrorMessage('No workspace open');
        return;
      }

      const projectPath = workspaceFolder.uri.fsPath;
      const scriptPath = path.join(
        context.extensionPath,
        'python',
        'extractor.py'
      );

      execFile('python', [scriptPath, projectPath], (err, stdout, stderr) => {
        if (err) {
          vscode.window.showErrorMessage(`Error: ${stderr || err.message}`);
          return;
        }

        vscode.window.showInformationMessage('Strings extracted successfully!');
        console.log(stdout);
      });
    }
  );

  context.subscriptions.push(disposable);
}

export function deactivate() {}

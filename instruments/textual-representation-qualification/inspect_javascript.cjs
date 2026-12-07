const filesystem = require('node:fs');
const typescript = require('typescript');
const sourceRecords = JSON.parse(filesystem.readFileSync(0, 'utf8'));
const outputRecords = [];
for (const sourceRecord of sourceRecords) {
  const sourceFile = typescript.createSourceFile(sourceRecord.member_filename, sourceRecord.source_text, typescript.ScriptTarget.Latest, true, typescript.ScriptKind.JS);
  const bindingRecords = [];
  const propertyRecords = [];
  function recordName(identifierNode, recordCategory, destinationRecords) {
    if (!identifierNode || !typescript.isIdentifier(identifierNode)) return;
    const sourceLocation = sourceFile.getLineAndCharacterOfPosition(identifierNode.getStart(sourceFile));
    const identifierText = identifierNode.text;
    destinationRecords.push({identifier_text: identifierText, record_category: recordCategory, source_line_number: sourceLocation.line + 1, source_column_number: sourceLocation.character + 1, meaningful_character_count: (identifierText.match(/[\p{L}\p{N}]/gu) || []).length});
  }
  function recordBinding(bindingNode, recordCategory) {
    if (!bindingNode) return;
    if (typescript.isIdentifier(bindingNode)) recordName(bindingNode, recordCategory, bindingRecords);
    else if (typescript.isObjectBindingPattern(bindingNode) || typescript.isArrayBindingPattern(bindingNode)) {
      for (const bindingElement of bindingNode.elements) if (typescript.isBindingElement(bindingElement)) recordBinding(bindingElement.name, recordCategory);
    }
  }
  function visitSyntax(syntaxNode) {
    if (typescript.isVariableDeclaration(syntaxNode)) recordBinding(syntaxNode.name, 'VARIABLE_BINDING');
    if (typescript.isParameter(syntaxNode)) recordBinding(syntaxNode.name, 'PARAMETER_BINDING');
    if (typescript.isFunctionDeclaration(syntaxNode) || typescript.isFunctionExpression(syntaxNode) || typescript.isClassDeclaration(syntaxNode) || typescript.isClassExpression(syntaxNode)) recordBinding(syntaxNode.name, 'DECLARATION_BINDING');
    if (typescript.isImportClause(syntaxNode) || typescript.isImportSpecifier(syntaxNode) || typescript.isNamespaceImport(syntaxNode)) recordBinding(syntaxNode.name, 'IMPORT_BINDING');
    if (typescript.isPropertyAssignment(syntaxNode) || typescript.isShorthandPropertyAssignment(syntaxNode) || typescript.isMethodDeclaration(syntaxNode)) recordName(syntaxNode.name, 'DECLARED_PROPERTY_CANDIDATE', propertyRecords);
    if (typescript.isPropertyAccessExpression(syntaxNode)) recordName(syntaxNode.name, 'ACCESSED_PROPERTY_CANDIDATE', propertyRecords);
    typescript.forEachChild(syntaxNode, visitSyntax);
  }
  visitSyntax(sourceFile);
  outputRecords.push({member_filename: sourceRecord.member_filename, parse_diagnostics: sourceFile.parseDiagnostics.map(diagnosticRecord => typescript.flattenDiagnosticMessageText(diagnosticRecord.messageText, '\n')), binding_count: bindingRecords.length, short_binding_records: bindingRecords.filter(bindingRecord => bindingRecord.meaningful_character_count < 5), property_count: propertyRecords.length, short_property_candidates: propertyRecords.filter(propertyRecord => propertyRecord.meaningful_character_count < 5)});
}
process.stdout.write(JSON.stringify({parser_version: typescript.version, member_records: outputRecords}));

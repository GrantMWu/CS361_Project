from PyQt5.QtWidgets import (
    QApplication, QWidget, QPushButton, QVBoxLayout, QHBoxLayout, 
    QLineEdit, QLabel, QListWidget, QFrame, QScrollArea, QGridLayout,
    QStackedWidget, QMainWindow, QDialog, QTextEdit, QListWidgetItem, QMessageBox)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QIcon
import sys

class MyWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Recipe App")
        self.setGeometry(100, 100, 800, 600)

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QVBoxLayout(self.central_widget)

        # Create the QStackedWidget
        self.stacked_widget = QStackedWidget()
        self.main_layout.addWidget(self.stacked_widget)

        self.init_pages()

    def init_pages(self):
        # Page 0: Recipe Search
        self.image_display_page = ImageDisplay(self)
        self.stacked_widget.addWidget(self.image_display_page)

        # Page 1: Recipe Results
        self.results_page = RecipeResultsWindow(self)
        self.stacked_widget.addWidget(self.results_page)

    def show_search_page(self):
        """Navigate to search page"""
        self.stacked_widget.setCurrentIndex(0)

    def show_results_page(self, recipes_data):
        """Navigate to results page and display recipes"""
        self.results_page.display_results(recipes_data)
        self.stacked_widget.setCurrentIndex(1)


class RecipeDetailModal(QDialog):
    """Modal dialog to display recipe details"""
    def __init__(self, recipe_data, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Recipe Details")
        self.setMinimumSize(600, 700)
        self.setModal(True)
        
        # Main layout
        main_layout = QVBoxLayout()
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # Title
        title_label = QLabel(recipe_data.get('title', 'Recipe'))
        title_label.setWordWrap(True)
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("font-size: 22px; font-weight: bold; margin-bottom: 10px; color: #ffffff;")
        main_layout.addWidget(title_label)
        
        # Scroll area for content
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none;")
        
        content_widget = QWidget()
        content_layout = QVBoxLayout()
        content_layout.setSpacing(15)
        
        # Ingredients section
        ingredients_label = QLabel("Ingredients:")
        ingredients_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #ffffff; margin-top: 10px;")
        content_layout.addWidget(ingredients_label)
        
        ingredients_text = QTextEdit()
        ingredients_text.setReadOnly(True)
        ingredients_text.setStyleSheet("background-color: #000000; padding: 10px; font-size: 13px; border: 1px solid #ddd; border-radius: 5px; color: #ffffff;")
        
        # Parse ingredients
        ingredients_list = recipe_data.get('extendedIngredients', [])
        if ingredients_list:
            ingredients_html = "<ul style='margin: 0; padding-left: 20px; color: #ffffff;'>"
            for ingredient in ingredients_list:
                original = ingredient.get('original', ingredient.get('name', ''))
                ingredients_html += f"<li style='color: #ffffff;'>{original}</li>"
            ingredients_html += "</ul>"
            ingredients_text.setHtml(ingredients_html)
        else:
            ingredients_text.setText("No ingredients available")
        
        ingredients_text.setMaximumHeight(200)
        content_layout.addWidget(ingredients_text)
        
        # Instructions section
        instructions_label = QLabel("Instructions:")
        instructions_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #ffffff; margin-top: 10px;")
        content_layout.addWidget(instructions_label)
        
        instructions_text = QTextEdit()
        instructions_text.setReadOnly(True)
        instructions_text.setStyleSheet("background-color: #000000; padding: 10px; font-size: 13px; border: 1px solid #ddd; border-radius: 5px; color: #ffffff;")
        
        # Parse instructions
        instructions = recipe_data.get('instructions', '')
        analyzed_instructions = recipe_data.get('analyzedInstructions', [])
        
        if analyzed_instructions and len(analyzed_instructions) > 0:
            steps = analyzed_instructions[0].get('steps', [])
            if steps:
                instructions_html = "<ol style='margin: 0; padding-left: 20px; color: #ffffff;'>"
                for step in steps:
                    step_text = step.get('step', '')
                    instructions_html += f"<li style='margin-bottom: 10px; color: #ffffff;'>{step_text}</li>"
                instructions_html += "</ol>"
                instructions_text.setHtml(instructions_html)
            else:
                instructions_text.setHtml(instructions if instructions else "No instructions available")
        elif instructions:
            instructions_text.setHtml(f"<div style='color: #ffffff;'>{instructions}</div>")
        else:
            instructions_text.setText("No instructions available")
        
        content_layout.addWidget(instructions_text)
        
        content_widget.setLayout(content_layout)
        scroll.setWidget(content_widget)
        main_layout.addWidget(scroll)
        
        # Close button
        close_btn = QPushButton("Close")
        close_btn.setStyleSheet("""
            padding: 10px 30px; 
            font-size: 14px; 
            font-weight: bold;
            background-color: #4CAF50;
            color: white;
            border-radius: 5px;
        """)
        close_btn.clicked.connect(self.close)
        main_layout.addWidget(close_btn, alignment=Qt.AlignCenter)
        
        self.setLayout(main_layout)


class ClickableRecipeCard(QFrame):
    """Custom clickable card widget for recipes"""
    clicked = pyqtSignal(int)  # Signal that emits recipe ID when clicked
    
    def __init__(self, recipe):
        super().__init__()
        self.recipe_id = recipe['id']
        self.recipe = recipe
        
        # Set cursor to pointing hand
        self.setCursor(Qt.PointingHandCursor)
        
        self.setFrameShape(QFrame.Box)
        self.setStyleSheet("""
            ClickableRecipeCard {
                background-color: white;
                border: 2px solid #ddd;
                border-radius: 8px;
                padding: 10px;
            }
            ClickableRecipeCard:hover {
                border: 2px solid #4CAF50;
                background-color: #f9f9f9;
            }
        """)
        
        card_layout = QVBoxLayout()
        
        # Recipe title
        title_label = QLabel(recipe['title'])
        title_label.setWordWrap(True)
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("color: black; font-size: 14px; font-weight: bold; margin-top: 10px;")
        card_layout.addWidget(title_label)
        
        self.setLayout(card_layout)
    
    def mousePressEvent(self, event):
        """Handle mouse click on the card"""
        if event.button() == Qt.LeftButton:
            # print(f"Recipe clicked! ID: {self.recipe_id}")
            self.clicked.emit(self.recipe_id)
        super().mousePressEvent(event)


class RecipeResultsWindow(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        
        # Main layout
        main_layout = QVBoxLayout()
        
        # Title
        title_label = QLabel("Recipe Results")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("font-size: 24px; font-weight: bold; margin: 20px;")
        main_layout.addWidget(title_label)
        
        # Scroll area for recipes
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none;")
        
        # Container widget for scroll area
        self.container = QWidget()
        self.grid_layout = QGridLayout()
        self.grid_layout.setSpacing(20)
        self.grid_layout.setContentsMargins(20, 20, 20, 20)
        
        self.container.setLayout(self.grid_layout)
        scroll.setWidget(self.container)
        main_layout.addWidget(scroll)
        
        # Back button
        back_btn = QPushButton("Back to Search")
        back_btn.setStyleSheet("""
            padding: 12px 40px; 
            font-size: 16px; 
            font-weight: bold;
            background-color: #4CAF50;
            color: white;
            border-radius: 5px;
            margin: 20px;
        """)
        back_btn.clicked.connect(self.go_back_to_search)
        main_layout.addWidget(back_btn, alignment=Qt.AlignCenter)
        
        self.setLayout(main_layout)
    
    def display_results(self, recipes_data):
        """Clear old results and display new recipes"""
        # Clear existing cards
        while self.grid_layout.count():
            child = self.grid_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        # Add new recipe cards
        results = recipes_data.get('results', [])
        if not results:
            # Check if it's a random recipe response
            recipes = recipes_data.get('recipes', [])
            if recipes:
                results = recipes
        
        for index, recipe in enumerate(results):
            recipe_card = ClickableRecipeCard(recipe)
            recipe_card.clicked.connect(self.on_recipe_clicked)
            
            row = index // 2
            col = index % 2
            self.grid_layout.addWidget(recipe_card, row, col)
    
    def on_recipe_clicked(self, recipe_id):
        """Handle recipe card click"""
        from recipe_search import get_recipe_info 
        # print(f"Opening recipe details for ID: {recipe_id}")
        
        # Get recipe details from API
        recipe_data = get_recipe_info(recipe_id)
        
        if recipe_data:
            # Show modal with recipe details
            modal = RecipeDetailModal(recipe_data, self)
            modal.exec_()

    def go_back_to_search(self):
        """Navigate back to search page"""
        self.main_window.show_search_page()


class ImageDisplay(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        
        # Initialize ingredient list
        self.ingredients = []
        
        # Main layout
        main_layout = QVBoxLayout()
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(30, 30, 30, 30)
        
        # Title label
        title_label = QLabel("Explore Recipes")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("font-size: 24px; font-weight: bold; margin-bottom: 10px;")
        main_layout.addWidget(title_label)
        
        # Description label
        desc_label = QLabel(
            "Add existing ingredients to search for recipes that use them.\n"
            "Click 'Add' or press Enter to add each ingredient.\n" 
            "Click the x next to each existing food item to delete the existing item\n"
            "Click search with no existing items for a random recipe search!"
        )
        desc_label.setWordWrap(True)
        desc_label.setAlignment(Qt.AlignCenter)
        desc_label.setStyleSheet("font-size: 12px; color: #fff; margin-bottom: 15px; padding: 0 20px;")
        main_layout.addWidget(desc_label)
        
        # Ingredient input section
        input_layout = QHBoxLayout()
        
        # Ingredient enter line edit
        self.ingredient_edit = QLineEdit()
        self.ingredient_edit.setPlaceholderText("Enter an ingredient...")
        self.ingredient_edit.setStyleSheet("padding: 8px; font-size: 14px;")
        self.ingredient_edit.returnPressed.connect(self.add_ingredient)
        input_layout.addWidget(self.ingredient_edit)
        
        # Add ingredient button
        self.add_ingredient_btn = QPushButton("Add")
        self.add_ingredient_btn.setStyleSheet("padding: 8px 20px; font-size: 14px;")
        self.add_ingredient_btn.clicked.connect(self.add_ingredient)
        input_layout.addWidget(self.add_ingredient_btn)
        
        main_layout.addLayout(input_layout)
        
        # Ingredient list section
        list_header_layout = QHBoxLayout()
        
        list_label = QLabel("Your Ingredients:")
        list_label.setStyleSheet("font-size: 14px; font-weight: bold; margin-top: 10px;")
        list_header_layout.addWidget(list_label)
        
        list_header_layout.addStretch()
        
        # Clear button
        self.clear_btn = QPushButton("Clear All")
        self.clear_btn.setStyleSheet("""
            padding: 5px 15px; 
            font-size: 12px;
            background-color: #f44336;
            color: white;
            border-radius: 3px;
        """)
        self.clear_btn.clicked.connect(self.confirm_clear_ingredients)
        list_header_layout.addWidget(self.clear_btn)
        
        main_layout.addLayout(list_header_layout)
        
        self.ingredient_list_widget = QListWidget()
        self.ingredient_list_widget.setStyleSheet("padding: 5px; font-size: 13px;")
        main_layout.addWidget(self.ingredient_list_widget)
        
        # Spacer to push search button to bottom
        main_layout.addStretch()
        
        # Search button (centered at bottom)
        search_layout = QHBoxLayout()
        search_layout.addStretch()
        self.search_btn = QPushButton("SEARCH RECIPES")
        self.search_btn.setStyleSheet("""
            padding: 12px 40px; 
            font-size: 16px; 
            font-weight: bold;
            background-color: #4CAF50;
            color: white;
            border-radius: 5px;
        """)
        self.search_btn.clicked.connect(self.search_recipe)
        search_layout.addWidget(self.search_btn)
        search_layout.addStretch()
        
        main_layout.addLayout(search_layout)
        
        self.setLayout(main_layout)
    
    def add_ingredient(self):
        """Takes text from ingredient_edit and adds it to the ingredient list"""
        ingredient = self.ingredient_edit.text().strip()
        
        if ingredient and ingredient not in self.ingredients:
            self.ingredients.append(ingredient)
            
            # Create list item with delete button
            item_widget = QWidget()
            item_layout = QHBoxLayout()
            item_layout.setContentsMargins(8, 5, 8, 5)
            item_layout.setSpacing(10)
            
            # Ingredient label
            ingredient_label = QLabel(ingredient)
            ingredient_label.setStyleSheet("font-size: 13px;")
            item_layout.addWidget(ingredient_label, stretch=1)
            
            # Delete button with trash icon (using X symbol)
            delete_btn = QPushButton("✕")
            delete_btn.setFixedSize(24, 24)
            delete_btn.setStyleSheet("""
                QPushButton {
                    font-size: 16px;
                    font-weight: bold;
                    color: #999;
                    background-color: transparent;
                    border: none;
                }
                QPushButton:hover {
                    color: #ff5252;
                    background-color: rgba(255, 82, 82, 0.1);
                    border-radius: 4px;
                }
            """)
            delete_btn.setToolTip("Delete ingredient")
            delete_btn.clicked.connect(lambda checked, ing=ingredient: self.delete_ingredient(ing))
            item_layout.addWidget(delete_btn)
            
            item_widget.setLayout(item_layout)
            
            # Add to list widget
            list_item = QListWidgetItem(self.ingredient_list_widget)
            list_item.setSizeHint(item_widget.sizeHint())
            self.ingredient_list_widget.addItem(list_item)
            self.ingredient_list_widget.setItemWidget(list_item, item_widget)
            
            self.ingredient_edit.clear()
            self.ingredient_edit.setFocus()
    
    def delete_ingredient(self, ingredient):
        """Delete a specific ingredient from the list"""
        if ingredient in self.ingredients:
            index = self.ingredients.index(ingredient)
            self.ingredients.remove(ingredient)
            
            # Remove from list widget
            self.ingredient_list_widget.takeItem(index)
    
    def confirm_clear_ingredients(self):
        """Show confirmation dialog before clearing all ingredients"""
        if not self.ingredients:
            return
        
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("Clear All Ingredients")
        msg_box.setIcon(QMessageBox.Warning)
        msg_box.setText("Are you sure you want to clear all ingredients?")
        msg_box.setInformativeText(
            "This will remove all ingredients from your list. "
            "You'll need to add them again if you want to search with specific ingredients."
        )
        msg_box.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        msg_box.setDefaultButton(QMessageBox.No)
        
        result = msg_box.exec_()
        
        if result == QMessageBox.Yes:
            self.clear_ingredients()
    
    def clear_ingredients(self):
        """Clear all ingredients from the list"""
        self.ingredients.clear()
        self.ingredient_list_widget.clear()
        self.ingredient_edit.setFocus()
    
    def search_recipe(self):
        """Trigger a search based on the ingredients included in the ingredient list"""
        from recipe_search import get_recipes, get_random_recipes
        
        # If no ingredients, do random search
        if not self.ingredients:
            # print("No ingredients specified, searching for random recipes...")
            recipes_data = get_random_recipes()
        else:
            # print("Searching with ingredients:", self.ingredients)
            ingredients = ", ".join(self.ingredients)
            recipes_data = get_recipes(ingredients)
        
        # Show results page using main window's method
        if recipes_data:
            self.main_window.show_results_page(recipes_data)


def main():
    app = QApplication(sys.argv)
    window = MyWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()

"""Tests for book catalogue endpoints."""
import pytest
import uuid


class TestBooksList:
    """Tests for listing books."""

    def test_list_books(self, client, seed_books):
        """Test basic book listing."""
        resp = client.get('/api/books?page=1&page_size=10')
        assert resp.status_code == 200
        data = resp.get_json()
        assert 'books' in data
        assert 'pagination' in data
        assert 'filters' in data
        assert isinstance(data['books'], list)
        assert len(data['books']) == 2

    def test_list_books_pagination(self, client, seed_books):
        """Test pagination parameters."""
        resp = client.get('/api/books?page=2&page_size=5')
        assert resp.status_code == 200
        data = resp.get_json()
        assert data['pagination']['page'] == 2
        assert data['pagination']['page_size'] == 5

    def test_list_books_page_size_limit(self, client, seed_books):
        """Test page_size is capped at 100."""
        resp = client.get('/api/books?page_size=200')
        assert resp.status_code == 200
        data = resp.get_json()
        assert data['pagination']['page_size'] == 100

    def test_list_books_sort_by_price_asc(self, client, seed_books):
        """Test sorting by price ascending."""
        resp = client.get('/api/books?sort_by=price&sort_order=asc')
        assert resp.status_code == 200
        data = resp.get_json()
        prices = [b['price_cents'] for b in data['books']]
        assert prices == sorted(prices)

    def test_list_books_sort_by_price_desc(self, client, seed_books):
        """Test sorting by price descending."""
        resp = client.get('/api/books?sort_by=price&sort_order=desc')
        assert resp.status_code == 200
        data = resp.get_json()
        prices = [b['price_cents'] for b in data['books']]
        assert prices == sorted(prices, reverse=True)

    def test_list_books_invalid_sort(self, client, seed_books):
        """Test invalid sort_by defaults to created_at."""
        resp = client.get('/api/books?sort_by=invalid&sort_order=desc')
        assert resp.status_code == 200
        data = resp.get_json()
        # Should not error, just default sort

    def test_list_books_sorts_localized_titles_before_pagination(self, client, seed_books):
        response = client.get('/api/books?lang=sl&sort_by=title&sort_order=asc&page_size=1')
        assert response.status_code == 200
        data = response.get_json()
        assert [book['title'] for book in data['books']] == ['Druga knjiga']
        assert data['pagination']['pages'] == 2

    def test_list_books_search(self, client, seed_books):
        """Test search parameter."""
        resp = client.get('/api/books?search=First')
        assert resp.status_code == 200
        data = resp.get_json()
        assert 'books' in data
        assert len(data['books']) == 1
        assert data['books'][0]['title'] == 'The First Book' or data['books'][0]['title'] == 'Prva knjiga'


class TestBooksFilters:
    """Tests for book filtering."""

    def test_filter_by_category(self, client, seed_books):
        """Test filtering by category."""
        resp = client.get('/api/books?category_id=00000000-0000-0000-0000-000000000000')
        assert resp.status_code == 200
        data = resp.get_json()
        assert 'books' in data

    def test_filter_by_publisher(self, client, seed_books):
        """Test filtering by publisher."""
        resp = client.get('/api/books?publisher_id=00000000-0000-0000-0000-000000000000')
        assert resp.status_code == 200
        data = resp.get_json()
        assert 'books' in data

    def test_filter_by_supplier(self, client, seed_books):
        """Test filtering by supplier."""
        resp = client.get('/api/books?supplier_id=00000000-0000-0000-0000-000000000000')
        assert resp.status_code == 200
        data = resp.get_json()
        assert 'books' in data

    def test_filter_by_format(self, client, seed_books):
        """Test filtering by format."""
        resp = client.get('/api/books?format=Hardcover')
        assert resp.status_code == 200
        data = resp.get_json()
        assert 'books' in data

    def test_filter_by_min_price(self, client, seed_books):
        """Test filtering by minimum price."""
        resp = client.get('/api/books?min_price=1000')
        assert resp.status_code == 200
        data = resp.get_json()
        for book in data['books']:
            assert book['price_cents'] >= 1000

    def test_filter_by_max_price(self, client, seed_books):
        """Test filtering by maximum price."""
        resp = client.get('/api/books?max_price=5000')
        assert resp.status_code == 200
        data = resp.get_json()
        for book in data['books']:
            assert book['price_cents'] <= 5000

    def test_filter_by_price_range(self, client, seed_books):
        """Test filtering by price range."""
        resp = client.get('/api/books?min_price=1000&max_price=5000')
        assert resp.status_code == 200
        data = resp.get_json()
        for book in data['books']:
            assert 1000 <= book['price_cents'] <= 5000

    def test_filter_min_price_greater_than_max(self, client, seed_books):
        """Test min_price > max_price returns 400."""
        resp = client.get('/api/books?min_price=5000&max_price=1000')
        assert resp.status_code == 400
        data = resp.get_json()
        assert 'min_price cannot exceed max_price' in data['error']

    def test_filter_availability_in_stock(self, client, seed_books):
        """Test availability filter: in_stock."""
        resp = client.get('/api/books?availability=in_stock')
        assert resp.status_code == 200
        data = resp.get_json()
        for book in data['books']:
            assert book['is_available'] is True
            assert book['stock_quantity'] > 0

    def test_filter_availability_out_of_stock(self, client, seed_books):
        """Test availability filter: out_of_stock."""
        resp = client.get('/api/books?availability=out_of_stock')
        assert resp.status_code == 200
        data = resp.get_json()
        for book in data['books']:
            assert book['is_available'] is False
            assert book['stock_quantity'] == 0

    def test_filter_availability_all(self, client, seed_books):
        """Test availability filter: all (no filter)."""
        resp = client.get('/api/books?availability=all')
        assert resp.status_code == 200
        data = resp.get_json()
        # Should return all books regardless of stock

    def test_filter_availability_invalid(self, client, seed_books):
        """Test invalid availability value returns 400."""
        resp = client.get('/api/books?availability=invalid')
        assert resp.status_code == 400
        data = resp.get_json()
        assert 'Invalid availability value' in data['error']

    def test_combined_filters(self, client, seed_books):
        """Test multiple filters combined."""
        resp = client.get('/api/books?availability=in_stock&min_price=1000&max_price=10000&sort_by=price&sort_order=asc')
        assert resp.status_code == 200
        data = resp.get_json()
        for book in data['books']:
            assert book['is_available'] is True
            assert 1000 <= book['price_cents'] <= 10000
        # Check sorting
        prices = [b['price_cents'] for b in data['books']]
        assert prices == sorted(prices)


class TestBooksDetail:
    """Tests for book detail endpoints."""

    def test_get_book_by_id(self, client, seed_books):
        """Test getting book by ID."""
        # Get a book ID from the seeded data
        resp = client.get('/api/books?page_size=1')
        book_id = resp.get_json()['books'][0]['id']

        resp = client.get(f'/api/books/{book_id}')
        assert resp.status_code == 200
        data = resp.get_json()
        assert data['id'] == book_id
        assert 'title' in data
        assert 'author' in data
        assert 'price' in data
        assert 'price_cents' in data
        assert 'is_available' in data
        assert 'image' in data

    def test_get_book_not_found(self, client, seed_books):
        """Test 404 for non-existent book ID."""
        fake_id = '00000000-0000-0000-0000-000000000000'
        resp = client.get(f'/api/books/{fake_id}')
        assert resp.status_code == 404
        data = resp.get_json()
        assert 'error' in data

    def test_get_book_invalid_id(self, client, seed_books):
        """Test 400 for invalid UUID format."""
        resp = client.get('/api/books/not-a-uuid')
        assert resp.status_code == 400
        data = resp.get_json()
        assert 'Invalid book ID' in data['error']

    def test_get_book_by_isbn(self, client, seed_books):
        """Test getting book by ISBN."""
        resp = client.get('/api/books/isbn/978-0-000-00001-0')
        assert resp.status_code == 200
        data = resp.get_json()
        assert data['isbn'] == '978-0-000-00001-0'

    def test_get_book_by_sku(self, client, seed_books):
        """Test getting book by SKU."""
        resp = client.get('/api/books/sku/BOOK-001')
        assert resp.status_code == 200
        data = resp.get_json()
        assert data['sku'] == 'BOOK-001'

    def test_language_parameter(self, client, seed_books):
        """Test lang parameter affects translations."""
        resp = client.get('/api/books?page_size=1&lang=en')
        assert resp.status_code == 200
        data = resp.get_json()
        # Should return books with English translations


class TestBooksCategories:
    """Tests for category endpoints."""

    def test_list_categories(self, client, seed_books):
        """Test listing categories."""
        resp = client.get('/api/books/categories')
        assert resp.status_code == 200
        data = resp.get_json()
        assert 'categories' in data
        assert isinstance(data['categories'], list)

    def test_create_category_admin(self, client, admin_headers, seed_books):
        """Test creating category as admin."""
        resp = client.post('/api/books/categories', json={
            'name': 'Test Category'
        }, headers=admin_headers)
        assert resp.status_code == 201
        data = resp.get_json()
        assert 'category' in data
        assert data['category']['name'] == 'Test Category'

    def test_create_category_non_admin(self, client, auth_headers, seed_books):
        """Test creating category as non-admin returns 403."""
        resp = client.post('/api/books/categories', json={
            'name': 'Test Category'
        }, headers=auth_headers)
        assert resp.status_code == 403


class TestBooksPublishers:
    """Tests for publisher endpoints."""

    def test_list_publishers(self, client, seed_books):
        """Test listing publishers."""
        resp = client.get('/api/books/publishers')
        assert resp.status_code == 200
        data = resp.get_json()
        assert 'publishers' in data
        assert isinstance(data['publishers'], list)


class TestBooksSuppliers:
    """Tests for supplier endpoints."""

    def test_list_suppliers(self, client, seed_books):
        """Test listing suppliers."""
        resp = client.get('/api/books/suppliers')
        assert resp.status_code == 200
        data = resp.get_json()
        assert 'suppliers' in data
        assert isinstance(data['suppliers'], list)


class TestBooksReviews:
    """Tests for review endpoints."""

    def test_get_reviews(self, client, seed_books):
        """Test getting reviews for a book."""
        # First get a book ID
        resp = client.get('/api/books?page_size=1')
        book_id = resp.get_json()['books'][0]['id']

        resp = client.get(f'/api/books/{book_id}/reviews')
        assert resp.status_code == 200
        data = resp.get_json()
        assert 'reviews' in data
        assert 'pagination' in data

    def test_create_review(self, client, auth_headers, seed_books):
        """Test creating a review."""
        # First get a book ID
        resp = client.get('/api/books?page_size=1')
        book_id = resp.get_json()['books'][0]['id']

        resp = client.post(f'/api/books/{book_id}/reviews', json={
            'rating': 5,
            'title': 'Great book!',
            'comment': 'Really enjoyed this book.'
        }, headers=auth_headers)
        assert resp.status_code == 201
        data = resp.get_json()
        assert 'review' in data
        assert data['review']['rating'] == 5

    def test_create_review_invalid_rating(self, client, auth_headers, seed_books):
        """Test creating review with invalid rating."""
        resp = client.get('/api/books?page_size=1')
        book_id = resp.get_json()['books'][0]['id']

        resp = client.post(f'/api/books/{book_id}/reviews', json={
            'rating': 6,  # Invalid
        }, headers=auth_headers)
        assert resp.status_code == 400

    def test_create_duplicate_review(self, client, auth_headers, seed_books):
        """Test creating duplicate review returns 409."""
        resp = client.get('/api/books?page_size=1')
        book_id = resp.get_json()['books'][0]['id']

        # First review
        client.post(f'/api/books/{book_id}/reviews', json={
            'rating': 5,
        }, headers=auth_headers)

        # Second review by same user
        resp = client.post(f'/api/books/{book_id}/reviews', json={
            'rating': 4,
        }, headers=auth_headers)
        assert resp.status_code == 409

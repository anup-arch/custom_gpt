<?php
/**
 * Plugin Name: Muvall Knowledge Base Integration
 * Description: Integrates Muvall product knowledge base with WordPress for enhanced search and product information.
 * Version: 1.0.0
 * Author: Muvall
 * License: GPL v2 or later
 */

// Prevent direct access
if (!defined('ABSPATH')) {
    exit;
}

class MuvallKnowledgeBase {
    
    private $api_base_url;
    
    public function __init__() {
        $this->api_base_url = get_option('muvall_api_url', 'http://localhost:5000/api');
        
        // Add hooks
        add_action('wp_enqueue_scripts', array($this, 'enqueue_scripts'));
        add_action('wp_ajax_muvall_search', array($this, 'ajax_search'));
        add_action('wp_ajax_nopriv_muvall_search', array($this, 'ajax_search'));
        add_action('wp_ajax_muvall_product_lookup', array($this, 'ajax_product_lookup'));
        add_action('wp_ajax_nopriv_muvall_product_lookup', array($this, 'ajax_product_lookup'));
        add_action('admin_menu', array($this, 'admin_menu'));
        add_action('wp_footer', array($this, 'add_search_widget'));
        
        // Add shortcodes
        add_shortcode('muvall_search', array($this, 'search_shortcode'));
        add_shortcode('muvall_product_lookup', array($this, 'product_lookup_shortcode'));
    }
    
    public function enqueue_scripts() {
        wp_enqueue_script('muvall-kb', plugin_dir_url(__FILE__) . 'js/muvall-kb.js', array('jquery'), '1.0.0', true);
        wp_enqueue_style('muvall-kb', plugin_dir_url(__FILE__) . 'css/muvall-kb.css', array(), '1.0.0');
        
        // Localize script with AJAX URL
        wp_localize_script('muvall-kb', 'muvall_ajax', array(
            'ajax_url' => admin_url('admin-ajax.php'),
            'nonce' => wp_create_nonce('muvall_nonce')
        ));
    }
    
    public function ajax_search() {
        check_ajax_referer('muvall_nonce', 'nonce');
        
        $query = sanitize_text_field($_POST['query']);
        $limit = intval($_POST['limit']) ?: 5;
        
        if (empty($query)) {
            wp_die(json_encode(array('error' => 'Query is required')));
        }
        
        $response = wp_remote_get($this->api_base_url . '/wordpress/search?q=' . urlencode($query) . '&limit=' . $limit);
        
        if (is_wp_error($response)) {
            wp_die(json_encode(array('error' => 'API request failed')));
        }
        
        $body = wp_remote_retrieve_body($response);
        $data = json_decode($body, true);
        
        wp_die(json_encode($data));
    }
    
    public function ajax_product_lookup() {
        check_ajax_referer('muvall_nonce', 'nonce');
        
        $code = sanitize_text_field($_POST['code']);
        
        if (empty($code)) {
            wp_die(json_encode(array('error' => 'Product code is required')));
        }
        
        $response = wp_remote_get($this->api_base_url . '/wordpress/product-lookup?code=' . urlencode($code));
        
        if (is_wp_error($response)) {
            wp_die(json_encode(array('error' => 'API request failed')));
        }
        
        $body = wp_remote_retrieve_body($response);
        $data = json_decode($body, true);
        
        wp_die(json_encode($data));
    }
    
    public function search_shortcode($atts) {
        $atts = shortcode_atts(array(
            'placeholder' => 'Search Muvall products...',
            'limit' => 5
        ), $atts);
        
        ob_start();
        ?>
        <div class="muvall-search-widget">
            <input type="text" id="muvall-search-input" placeholder="<?php echo esc_attr($atts['placeholder']); ?>" />
            <button id="muvall-search-btn">Search</button>
            <div id="muvall-search-results"></div>
        </div>
        <script>
        jQuery(document).ready(function($) {
            $('#muvall-search-btn').click(function() {
                var query = $('#muvall-search-input').val();
                if (query) {
                    $.ajax({
                        url: muvall_ajax.ajax_url,
                        type: 'POST',
                        data: {
                            action: 'muvall_search',
                            query: query,
                            limit: <?php echo intval($atts['limit']); ?>,
                            nonce: muvall_ajax.nonce
                        },
                        success: function(response) {
                            var data = JSON.parse(response);
                            if (data.success && data.results) {
                                var html = '<h3>Search Results for "' + data.query + '"</h3>';
                                data.results.forEach(function(result) {
                                    html += '<div class="muvall-result">';
                                    html += '<h4>' + result.title + '</h4>';
                                    html += '<p>' + result.content + '</p>';
                                    html += '<small>Source: ' + result.source + ' | Relevance: ' + (result.relevance * 100).toFixed(1) + '%</small>';
                                    html += '</div>';
                                });
                                $('#muvall-search-results').html(html);
                            } else {
                                $('#muvall-search-results').html('<p>No results found.</p>');
                            }
                        }
                    });
                }
            });
        });
        </script>
        <?php
        return ob_get_clean();
    }
    
    public function product_lookup_shortcode($atts) {
        $atts = shortcode_atts(array(
            'placeholder' => 'Enter product code...'
        ), $atts);
        
        ob_start();
        ?>
        <div class="muvall-product-lookup">
            <input type="text" id="muvall-product-code" placeholder="<?php echo esc_attr($atts['placeholder']); ?>" />
            <button id="muvall-lookup-btn">Lookup Product</button>
            <div id="muvall-product-info"></div>
        </div>
        <script>
        jQuery(document).ready(function($) {
            $('#muvall-lookup-btn').click(function() {
                var code = $('#muvall-product-code').val();
                if (code) {
                    $.ajax({
                        url: muvall_ajax.ajax_url,
                        type: 'POST',
                        data: {
                            action: 'muvall_product_lookup',
                            code: code,
                            nonce: muvall_ajax.nonce
                        },
                        success: function(response) {
                            var data = JSON.parse(response);
                            if (data.success && data.product) {
                                var html = '<h3>Product: ' + data.product.product_code + '</h3>';
                                
                                if (data.product.specifications.length > 0) {
                                    html += '<h4>Specifications</h4>';
                                    data.product.specifications.forEach(function(spec) {
                                        html += '<p>' + spec + '</p>';
                                    });
                                }
                                
                                if (data.product.features.length > 0) {
                                    html += '<h4>Features</h4>';
                                    data.product.features.forEach(function(feature) {
                                        html += '<p>' + feature + '</p>';
                                    });
                                }
                                
                                if (data.product.applications.length > 0) {
                                    html += '<h4>Applications</h4>';
                                    data.product.applications.forEach(function(app) {
                                        html += '<p>' + app + '</p>';
                                    });
                                }
                                
                                $('#muvall-product-info').html(html);
                            } else {
                                $('#muvall-product-info').html('<p>Product not found.</p>');
                            }
                        }
                    });
                }
            });
        });
        </script>
        <?php
        return ob_get_clean();
    }
    
    public function admin_menu() {
        add_options_page(
            'Muvall Knowledge Base Settings',
            'Muvall KB',
            'manage_options',
            'muvall-kb-settings',
            array($this, 'admin_page')
        );
    }
    
    public function admin_page() {
        if (isset($_POST['submit'])) {
            update_option('muvall_api_url', sanitize_url($_POST['api_url']));
            echo '<div class="notice notice-success"><p>Settings saved!</p></div>';
        }
        
        $api_url = get_option('muvall_api_url', 'http://localhost:5000/api');
        ?>
        <div class="wrap">
            <h1>Muvall Knowledge Base Settings</h1>
            <form method="post">
                <table class="form-table">
                    <tr>
                        <th scope="row">API Base URL</th>
                        <td>
                            <input type="url" name="api_url" value="<?php echo esc_attr($api_url); ?>" class="regular-text" />
                            <p class="description">The base URL for the Muvall Knowledge Base API</p>
                        </td>
                    </tr>
                </table>
                <?php submit_button(); ?>
            </form>
            
            <h2>Usage</h2>
            <p>Use these shortcodes to add Muvall knowledge base functionality to your pages:</p>
            <ul>
                <li><code>[muvall_search]</code> - Add a search widget</li>
                <li><code>[muvall_product_lookup]</code> - Add a product lookup widget</li>
            </ul>
            
            <h2>API Status</h2>
            <?php
            $response = wp_remote_get($api_url . '/health');
            if (is_wp_error($response)) {
                echo '<p style="color: red;">❌ API is not accessible</p>';
            } else {
                $body = wp_remote_retrieve_body($response);
                $data = json_decode($body, true);
                if ($data && $data['status'] === 'healthy') {
                    echo '<p style="color: green;">✅ API is running</p>';
                    if (isset($data['stats'])) {
                        echo '<p>Knowledge Base Stats:</p>';
                        echo '<ul>';
                        echo '<li>Total chunks: ' . $data['stats']['total_chunks'] . '</li>';
                        echo '<li>Total files: ' . $data['stats']['total_files'] . '</li>';
                        echo '<li>Vector search: ' . ($data['stats']['vector_search_available'] ? 'Available' : 'Not available') . '</li>';
                        echo '</ul>';
                    }
                } else {
                    echo '<p style="color: orange;">⚠️ API responded but status unclear</p>';
                }
            }
            ?>
        </div>
        <?php
    }
    
    public function add_search_widget() {
        ?>
        <div id="muvall-floating-search" style="display: none;">
            <div class="muvall-search-header">
                <h3>Muvall Product Search</h3>
                <button id="muvall-close-search">×</button>
            </div>
            <div class="muvall-search-content">
                <input type="text" id="muvall-floating-input" placeholder="Search products, materials, applications..." />
                <button id="muvall-floating-btn">Search</button>
                <div id="muvall-floating-results"></div>
            </div>
        </div>
        <button id="muvall-search-trigger" title="Search Muvall Products">🔍</button>
        <?php
    }
}

// Initialize the plugin
new MuvallKnowledgeBase();

// Activation hook
register_activation_hook(__FILE__, function() {
    add_option('muvall_api_url', 'http://localhost:5000/api');
});

// Deactivation hook
register_deactivation_hook(__FILE__, function() {
    // Clean up if needed
});
